from fastapi import APIRouter, Depends, Query, Header
from sqlalchemy.orm import Session, joinedload
from database import get_db
from models import Product, FarmerProfile, Address, User
from schemas import ProductOut
from jose import jwt

router = APIRouter(prefix="/api/products", tags=["Products"])

SECRET_KEY = "farm2table-secret-key-change-in-production"
ALGORITHM = "HS256"


@router.get("/", response_model=list[ProductOut])
def list_products(
    category: str = Query(None),
    search: str = Query(None),
    min_price: float = Query(None),
    max_price: float = Query(None),
    authorization: str = Header(None),
    db: Session = Depends(get_db),
):
    # ── Determine consumer's city (if logged in) ──
    consumer_city = None
    if authorization and authorization.startswith("Bearer "):
        try:
            token = authorization.split(" ")[1]
            payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
            user_id = payload.get("user_id")
            user = db.query(User).filter(User.user_id == user_id).first()
            if user and user.role == "CONSUMER":
                addr = db.query(Address).filter(
                    Address.user_id == user_id
                ).first()
                if addr:
                    consumer_city = addr.city
        except Exception:
            pass  # If token is invalid, show all products

    # Only show products from verified farmers
    q = db.query(Product).join(
        FarmerProfile, Product.farmer_id == FarmerProfile.farmer_id
    ).filter(
        Product.status == "AVAILABLE",
        FarmerProfile.verified == True,
    )

    # ── Filter by consumer's city ──
    if consumer_city:
        # Get farmer IDs that are in the consumer's city
        farmer_ids_in_city = (
            db.query(Address.user_id)
            .filter(Address.city == consumer_city)
            .subquery()
        )
        q = q.filter(Product.farmer_id.in_(farmer_ids_in_city))

    if category:
        q = q.filter(Product.category == category)
    if search:
        q = q.filter(Product.name.ilike(f"%{search}%"))
    if min_price is not None:
        q = q.filter(Product.price >= min_price)
    if max_price is not None:
        q = q.filter(Product.price <= max_price)
    products = q.all()
    result = []
    for p in products:
        farmer = db.query(FarmerProfile).filter(FarmerProfile.farmer_id == p.farmer_id).first()
        farmer_addr = db.query(Address).filter(Address.user_id == p.farmer_id).first()
        result.append(ProductOut(
            product_id=p.product_id,
            farmer_id=p.farmer_id,
            name=p.name,
            description=p.description,
            category=p.category,
            unit=p.unit,
            price=float(p.price),
            stock_qty=p.stock_qty,
            harvest_date=p.harvest_date,
            location=farmer_addr.city if farmer_addr else p.location,
            rating=float(p.rating) if p.rating else None,
            primary_image_url=p.primary_image_url,
            status=p.status,
            farmer_name=farmer.farmer_name if farmer else None,
        ))
    return result


@router.get("/categories")
def get_categories(db: Session = Depends(get_db)):
    cats = db.query(Product.category).distinct().all()
    return [c[0] for c in cats]


@router.get("/{product_id}", response_model=ProductOut)
def get_product(product_id: int, db: Session = Depends(get_db)):
    p = db.query(Product).filter(Product.product_id == product_id).first()
    if not p:
        from fastapi import HTTPException
        raise HTTPException(status_code=404, detail="Product not found")
    farmer = db.query(FarmerProfile).filter(FarmerProfile.farmer_id == p.farmer_id).first()
    return ProductOut(
        product_id=p.product_id,
        farmer_id=p.farmer_id,
        name=p.name,
        description=p.description,
        category=p.category,
        unit=p.unit,
        price=float(p.price),
        stock_qty=p.stock_qty,
        harvest_date=p.harvest_date,
        location=p.location,
        rating=float(p.rating) if p.rating else None,
        primary_image_url=p.primary_image_url,
        status=p.status,
        farmer_name=farmer.farmer_name if farmer else None,
    )
