from fastapi import APIRouter, Depends, HTTPException, Header
from sqlalchemy.orm import Session
from database import get_db
from models import (
    FarmerProfile, Product, AnalyticsFarmer, OrganicCertificate,
    User, OrderFarmer
)
from schemas import (
    FarmerProfileOut, ProductOut, ProductCreate, ProductUpdate,
    FarmerAnalyticsOut, CertificateOut
)
from jose import jwt

router = APIRouter(prefix="/api/farmers", tags=["Farmers"])

SECRET_KEY = "farm2table-secret-key-change-in-production"
ALGORITHM = "HS256"


def get_current_user(authorization: str = Header(None), db: Session = Depends(get_db)):
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Not authenticated")
    token = authorization.split(" ")[1]
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        user_id = payload.get("user_id")
        user = db.query(User).filter(User.user_id == user_id).first()
        if not user:
            raise HTTPException(status_code=401, detail="User not found")
        return user
    except Exception:
        raise HTTPException(status_code=401, detail="Invalid token")


@router.get("/profile", response_model=FarmerProfileOut)
def get_farmer_profile(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    profile = db.query(FarmerProfile).filter(FarmerProfile.farmer_id == user.user_id).first()
    if not profile:
        raise HTTPException(status_code=404, detail="Farmer profile not found")
    return profile


@router.get("/products", response_model=list[ProductOut])
def get_farmer_products(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    products = db.query(Product).filter(Product.farmer_id == user.user_id).all()
    farmer = db.query(FarmerProfile).filter(FarmerProfile.farmer_id == user.user_id).first()
    return [ProductOut(
        product_id=p.product_id, farmer_id=p.farmer_id, name=p.name,
        description=p.description, category=p.category, unit=p.unit,
        price=float(p.price), stock_qty=p.stock_qty, harvest_date=p.harvest_date,
        location=p.location, rating=float(p.rating) if p.rating else None,
        primary_image_url=p.primary_image_url, status=p.status,
        farmer_name=farmer.farmer_name if farmer else None,
    ) for p in products]


@router.post("/products", response_model=ProductOut)
def create_product(data: ProductCreate, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    # Check if farmer is verified by admin before allowing product listing
    farmer_profile = db.query(FarmerProfile).filter(FarmerProfile.farmer_id == user.user_id).first()
    if not farmer_profile:
        raise HTTPException(status_code=404, detail="Farmer profile not found")
    if not farmer_profile.verified:
        raise HTTPException(
            status_code=403,
            detail="Your account must be verified by an admin before you can list products. Please wait for admin approval."
        )
    product = Product(
        farmer_id=user.user_id, name=data.name, description=data.description,
        category=data.category, unit=data.unit, price=data.price,
        stock_qty=data.stock_qty, harvest_date=data.harvest_date,
        location=data.location, status="AVAILABLE",
    )
    db.add(product)
    db.commit()
    db.refresh(product)
    farmer = db.query(FarmerProfile).filter(FarmerProfile.farmer_id == user.user_id).first()
    return ProductOut(
        product_id=product.product_id, farmer_id=product.farmer_id,
        name=product.name, description=product.description,
        category=product.category, unit=product.unit,
        price=float(product.price), stock_qty=product.stock_qty,
        harvest_date=product.harvest_date, location=product.location,
        rating=None, primary_image_url=product.primary_image_url,
        status=product.status,
        farmer_name=farmer.farmer_name if farmer else None,
    )


@router.put("/products/{product_id}", response_model=ProductOut)
def update_product(product_id: int, data: ProductUpdate, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    # Check if farmer is verified by admin before allowing product updates
    farmer_profile = db.query(FarmerProfile).filter(FarmerProfile.farmer_id == user.user_id).first()
    if not farmer_profile:
        raise HTTPException(status_code=404, detail="Farmer profile not found")
    if not farmer_profile.verified:
        raise HTTPException(
            status_code=403,
            detail="Your account must be verified by an admin before you can update products. Please wait for admin approval."
        )
    product = db.query(Product).filter(
        Product.product_id == product_id, Product.farmer_id == user.user_id
    ).first()
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    if data.name: product.name = data.name
    if data.description is not None: product.description = data.description
    if data.category: product.category = data.category
    if data.unit: product.unit = data.unit
    if data.price is not None: product.price = data.price
    if data.stock_qty is not None: product.stock_qty = data.stock_qty
    if data.status: product.status = data.status
    db.commit()
    db.refresh(product)
    farmer = db.query(FarmerProfile).filter(FarmerProfile.farmer_id == user.user_id).first()
    return ProductOut(
        product_id=product.product_id, farmer_id=product.farmer_id,
        name=product.name, description=product.description,
        category=product.category, unit=product.unit,
        price=float(product.price), stock_qty=product.stock_qty,
        harvest_date=product.harvest_date, location=product.location,
        rating=float(product.rating) if product.rating else None,
        primary_image_url=product.primary_image_url, status=product.status,
        farmer_name=farmer.farmer_name if farmer else None,
    )


@router.get("/analytics", response_model=list[FarmerAnalyticsOut])
def get_farmer_analytics(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return db.query(AnalyticsFarmer).filter(AnalyticsFarmer.farmer_id == user.user_id).all()


@router.get("/certificates", response_model=list[CertificateOut])
def get_farmer_certificates(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return db.query(OrganicCertificate).filter(OrganicCertificate.farmer_id == user.user_id).all()


@router.get("/orders-summary")
def get_farmer_orders_summary(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    ofs = db.query(OrderFarmer).filter(OrderFarmer.farmer_id == user.user_id).all()
    total_orders = len(ofs)
    total_revenue = sum(float(of.grand_total or 0) for of in ofs)
    by_status = {}
    for of in ofs:
        by_status[of.status] = by_status.get(of.status, 0) + 1
    return {
        "total_orders": total_orders,
        "total_revenue": total_revenue,
        "by_status": by_status,
    }
