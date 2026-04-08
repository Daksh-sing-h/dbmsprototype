from fastapi import APIRouter, Depends, HTTPException, Header
from sqlalchemy.orm import Session
from database import get_db
from models import ConsumerProfile, AnalyticsConsumer, FavoriteItem, Product, User
from schemas import ConsumerAnalyticsOut, FavoriteOut, FavoriteCreate
from jose import jwt

router = APIRouter(prefix="/api/consumers", tags=["Consumers"])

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


@router.get("/analytics", response_model=list[ConsumerAnalyticsOut])
def get_consumer_analytics(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return db.query(AnalyticsConsumer).filter(AnalyticsConsumer.consumer_id == user.user_id).all()


@router.get("/favorites", response_model=list[FavoriteOut])
def get_favorites(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    favs = db.query(FavoriteItem).filter(FavoriteItem.user_id == user.user_id).all()
    result = []
    for f in favs:
        product = db.query(Product).filter(Product.product_id == f.product_id).first()
        result.append(FavoriteOut(
            favorite_item_id=f.favorite_item_id,
            product_id=f.product_id,
            product_name=product.name if product else None,
            product_price=float(product.price) if product else None,
            product_category=product.category if product else None,
            product_image=product.primary_image_url if product else None,
            created_at=f.created_at,
        ))
    return result


@router.post("/favorites", response_model=FavoriteOut)
def add_favorite(data: FavoriteCreate, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    existing = db.query(FavoriteItem).filter(
        FavoriteItem.user_id == user.user_id,
        FavoriteItem.product_id == data.product_id,
    ).first()
    if existing:
        raise HTTPException(status_code=400, detail="Already in favorites")
    fav = FavoriteItem(user_id=user.user_id, product_id=data.product_id)
    db.add(fav)
    db.commit()
    db.refresh(fav)
    product = db.query(Product).filter(Product.product_id == data.product_id).first()
    return FavoriteOut(
        favorite_item_id=fav.favorite_item_id,
        product_id=fav.product_id,
        product_name=product.name if product else None,
        product_price=float(product.price) if product else None,
        product_category=product.category if product else None,
        product_image=product.primary_image_url if product else None,
        created_at=fav.created_at,
    )


@router.delete("/favorites/{fav_id}")
def remove_favorite(fav_id: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    fav = db.query(FavoriteItem).filter(
        FavoriteItem.favorite_item_id == fav_id,
        FavoriteItem.user_id == user.user_id,
    ).first()
    if not fav:
        raise HTTPException(status_code=404, detail="Favorite not found")
    db.delete(fav)
    db.commit()
    return {"message": "Removed from favorites"}
