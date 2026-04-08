from fastapi import APIRouter, Depends, HTTPException, Header
from sqlalchemy.orm import Session
from database import get_db
from models import Review, User, FarmerProfile
from schemas import ReviewOut, ReviewCreate
from jose import jwt

router = APIRouter(prefix="/api/reviews", tags=["Reviews"])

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


@router.get("/product/{product_id}", response_model=list[ReviewOut])
def get_product_reviews(product_id: int, db: Session = Depends(get_db)):
    # Get all order_farmer_ids for this product's farmer
    from models import Product, OrderFarmer
    product = db.query(Product).filter(Product.product_id == product_id).first()
    if not product:
        return []
    reviews = db.query(Review).filter(Review.farmer_id == product.farmer_id).all()
    return [ReviewOut(
        review_id=r.review_id, order_id=r.order_id, consumer_id=r.consumer_id,
        farmer_id=r.farmer_id, consumer_name=r.consumer_name,
        rating=float(r.rating), comment=r.comment, created_at=r.created_at,
    ) for r in reviews]


@router.get("/farmer/{farmer_id}", response_model=list[ReviewOut])
def get_farmer_reviews(farmer_id: int, db: Session = Depends(get_db)):
    reviews = db.query(Review).filter(Review.farmer_id == farmer_id).all()
    return [ReviewOut(
        review_id=r.review_id, order_id=r.order_id, consumer_id=r.consumer_id,
        farmer_id=r.farmer_id, consumer_name=r.consumer_name,
        rating=float(r.rating), comment=r.comment, created_at=r.created_at,
    ) for r in reviews]


@router.post("/", response_model=ReviewOut)
def create_review(data: ReviewCreate, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    review = Review(
        order_id=data.order_id,
        order_farmer_id=data.order_farmer_id,
        consumer_id=user.user_id,
        farmer_id=data.farmer_id,
        consumer_name=user.name,
        rating=data.rating,
        comment=data.comment,
    )
    db.add(review)
    db.commit()
    db.refresh(review)
    return ReviewOut(
        review_id=review.review_id, order_id=review.order_id,
        consumer_id=review.consumer_id, farmer_id=review.farmer_id,
        consumer_name=review.consumer_name, rating=float(review.rating),
        comment=review.comment, created_at=review.created_at,
    )
