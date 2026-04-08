from fastapi import APIRouter, Depends, HTTPException, Header
from sqlalchemy.orm import Session
from database import get_db
from models import CartItem, Product, User
from schemas import CartItemOut, CartItemCreate, CartItemUpdate
from jose import jwt

router = APIRouter(prefix="/api/cart", tags=["Cart"])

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


@router.get("/", response_model=list[CartItemOut])
def get_cart(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    items = db.query(CartItem).filter(CartItem.user_id == user.user_id).all()
    result = []
    for item in items:
        product = db.query(Product).filter(Product.product_id == item.product_id).first()
        result.append(CartItemOut(
            cart_item_id=item.cart_item_id,
            user_id=item.user_id,
            product_id=item.product_id,
            quantity=item.quantity,
            unit_price_snapshot=float(item.unit_price_snapshot) if item.unit_price_snapshot else None,
            product_name=product.name if product else None,
            product_category=product.category if product else None,
            product_unit=product.unit if product else None,
            product_image=product.primary_image_url if product else None,
            product_stock_qty=product.stock_qty if product else None,
        ))
    return result


@router.post("/", response_model=CartItemOut)
def add_to_cart(data: CartItemCreate, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    product = db.query(Product).filter(Product.product_id == data.product_id).first()
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    if product.stock_qty <= 0:
        raise HTTPException(status_code=409, detail=f"'{product.name}' is out of stock")

    existing = db.query(CartItem).filter(
        CartItem.user_id == user.user_id,
        CartItem.product_id == data.product_id
    ).first()
    if existing:
        new_qty = existing.quantity + data.quantity
        if new_qty > product.stock_qty:
            raise HTTPException(
                status_code=409,
                detail=f"Cannot add {data.quantity} more — only {product.stock_qty} in stock "
                       f"(you already have {existing.quantity} in your cart)"
            )
        existing.quantity = new_qty
        db.commit()
        db.refresh(existing)
        return CartItemOut(
            cart_item_id=existing.cart_item_id,
            user_id=existing.user_id,
            product_id=existing.product_id,
            quantity=existing.quantity,
            unit_price_snapshot=float(existing.unit_price_snapshot) if existing.unit_price_snapshot else float(product.price),
            product_name=product.name,
            product_category=product.category,
            product_unit=product.unit,
            product_image=product.primary_image_url,
            product_stock_qty=product.stock_qty,
        )

    item = CartItem(
        user_id=user.user_id,
        product_id=data.product_id,
        quantity=data.quantity,
        unit_price_snapshot=product.price,
    )
    db.add(item)
    db.commit()
    db.refresh(item)
    return CartItemOut(
        cart_item_id=item.cart_item_id,
        user_id=item.user_id,
        product_id=item.product_id,
        quantity=item.quantity,
        unit_price_snapshot=float(item.unit_price_snapshot) if item.unit_price_snapshot else None,
        product_name=product.name,
        product_category=product.category,
        product_unit=product.unit,
        product_image=product.primary_image_url,
        product_stock_qty=product.stock_qty,
    )


@router.put("/{cart_item_id}", response_model=CartItemOut)
def update_cart_item(cart_item_id: int, data: CartItemUpdate, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    item = db.query(CartItem).filter(
        CartItem.cart_item_id == cart_item_id,
        CartItem.user_id == user.user_id
    ).first()
    if not item:
        raise HTTPException(status_code=404, detail="Cart item not found")

    product = db.query(Product).filter(Product.product_id == item.product_id).first()
    if not product:
         raise HTTPException(status_code=404, detail="Product not found")

    if data.quantity > product.stock_qty:
        raise HTTPException(
            status_code=409,
            detail=f"Cannot update to {data.quantity} — only {product.stock_qty} in stock"
        )

    item.quantity = data.quantity
    db.commit()
    db.refresh(item)
    product = db.query(Product).filter(Product.product_id == item.product_id).first()
    return CartItemOut(
        cart_item_id=item.cart_item_id,
        user_id=item.user_id,
        product_id=item.product_id,
        quantity=item.quantity,
        unit_price_snapshot=float(item.unit_price_snapshot) if item.unit_price_snapshot else None,
        product_name=product.name if product else None,
        product_category=product.category if product else None,
        product_unit=product.unit if product else None,
        product_image=product.primary_image_url if product else None,
        product_stock_qty=product.stock_qty if product else None,
    )


@router.delete("/{cart_item_id}")
def remove_from_cart(cart_item_id: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    item = db.query(CartItem).filter(
        CartItem.cart_item_id == cart_item_id,
        CartItem.user_id == user.user_id
    ).first()
    if not item:
        raise HTTPException(status_code=404, detail="Cart item not found")
    db.delete(item)
    db.commit()
    return {"message": "Item removed"}
