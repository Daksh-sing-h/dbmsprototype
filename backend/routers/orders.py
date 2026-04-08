from fastapi import APIRouter, Depends, HTTPException, Header
from sqlalchemy.orm import Session
from database import get_db
from models import (
    Order, OrderFarmer, OrderItem, CartItem, Product, User, Payment, FarmerProfile
)
from schemas import OrderOut, OrderCreate, OrderFarmerOut, OrderItemOut
from jose import jwt
from decimal import Decimal

router = APIRouter(prefix="/api/orders", tags=["Orders"])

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


def build_order_out(order, db):
    order_farmers_out = []
    ofs = db.query(OrderFarmer).filter(OrderFarmer.order_id == order.order_id).all()
    for of in ofs:
        farmer = db.query(FarmerProfile).filter(FarmerProfile.farmer_id == of.farmer_id).first()
        items = db.query(OrderItem).filter(OrderItem.order_farmer_id == of.order_farmer_id).all()
        items_out = []
        for item in items:
            product = db.query(Product).filter(Product.product_id == item.product_id).first()
            items_out.append(OrderItemOut(
                order_item_id=item.order_item_id,
                product_id=item.product_id,
                product_name=product.name if product else None,
                quantity=item.quantity,
                unit_price_at_purchase=float(item.unit_price_at_purchase) if item.unit_price_at_purchase else None,
                line_total=float(item.line_total) if item.line_total else None,
            ))
        order_farmers_out.append(OrderFarmerOut(
            order_farmer_id=of.order_farmer_id,
            farmer_id=of.farmer_id,
            farmer_name=farmer.farmer_name if farmer else None,
            sub_total=float(of.sub_total),
            discount_total=float(of.discount_total) if of.discount_total else None,
            tax_total=float(of.tax_total) if of.tax_total else None,
            delivery_fee=float(of.delivery_fee) if of.delivery_fee else None,
            grand_total=float(of.grand_total) if of.grand_total else None,
            status=of.status,
            items=items_out,
        ))
    return OrderOut(
        order_id=order.order_id,
        consumer_id=order.consumer_id,
        order_total=float(order.order_total),
        discount_total=float(order.discount_total) if order.discount_total else None,
        tax_total=float(order.tax_total) if order.tax_total else None,
        delivery_fee_total=float(order.delivery_fee_total) if order.delivery_fee_total else None,
        status=order.status,
        payment_method=order.payment_method,
        payment_status=order.payment_status,
        customer_name=order.customer_name,
        order_farmers=order_farmers_out,
    )


@router.get("/", response_model=list[OrderOut])
def list_orders(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    if user.role == "CONSUMER":
        orders = db.query(Order).filter(Order.consumer_id == user.user_id).all()
    elif user.role == "FARMER":
        of_ids = db.query(OrderFarmer.order_id).filter(OrderFarmer.farmer_id == user.user_id).distinct().all()
        order_ids = [o[0] for o in of_ids]
        orders = db.query(Order).filter(Order.order_id.in_(order_ids)).all() if order_ids else []
    else:
        orders = db.query(Order).all()
    return [build_order_out(o, db) for o in orders]


@router.get("/{order_id}", response_model=OrderOut)
def get_order(order_id: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    order = db.query(Order).filter(Order.order_id == order_id).first()
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")
    return build_order_out(order, db)


@router.post("/", response_model=OrderOut)
def create_order(data: OrderCreate, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    """
    Place an order using a database transaction with row-level locking
    (SELECT ... FOR UPDATE) to prevent overselling when multiple users
    checkout simultaneously.
    """
    cart_items = db.query(CartItem).filter(CartItem.user_id == user.user_id).all()
    if not cart_items:
        raise HTTPException(status_code=400, detail="Cart is empty")

    try:
        # ── Step 1: Lock product rows & validate stock ──
        product_ids = [ci.product_id for ci in cart_items]
        locked_products = (
            db.query(Product)
            .filter(Product.product_id.in_(product_ids))
            .with_for_update()          # SELECT ... FOR UPDATE — row-level lock
            .all()
        )
        product_map = {p.product_id: p for p in locked_products}

        # Check every cart item has enough stock
        insufficient = []
        for ci in cart_items:
            product = product_map.get(ci.product_id)
            if not product:
                insufficient.append(f"Product ID {ci.product_id} no longer exists")
            elif product.stock_qty < ci.quantity:
                insufficient.append(
                    f"'{product.name}' has only {product.stock_qty} in stock, "
                    f"but you requested {ci.quantity}"
                )
        if insufficient:
            db.rollback()
            raise HTTPException(
                status_code=409,
                detail="Insufficient stock: " + "; ".join(insufficient)
            )

        # ── Step 2: Stock deduction is handled by the MySQL
        #    AFTER INSERT trigger `reduce_stock_after_order` on order_items.
        #    We only validate here; the trigger does the actual deduction.

        # ── Step 3: Calculate order total ──
        total = Decimal(0)
        for ci in cart_items:
            price = ci.unit_price_snapshot if ci.unit_price_snapshot else product_map[ci.product_id].price
            total += price * ci.quantity

        # ── Step 4: Create the order ──
        order = Order(
            consumer_id=user.user_id,
            order_total=total,
            status="PLACED",
            payment_method=data.payment_method,
            payment_status="PAID",
            customer_name=user.name,
            delivery_address_id=data.delivery_address_id,
        )
        db.add(order)
        db.flush()  # Get order.order_id without committing

        # ── Step 5: Group cart items by farmer ──
        farmer_items = {}
        for ci in cart_items:
            product = product_map[ci.product_id]
            fid = product.farmer_id
            if fid not in farmer_items:
                farmer_items[fid] = []
            farmer_items[fid].append((ci, product))

        for farmer_id, items in farmer_items.items():
            sub = sum((ci.unit_price_snapshot or p.price) * ci.quantity for ci, p in items)
            of = OrderFarmer(
                order_id=order.order_id,
                farmer_id=farmer_id,
                sub_total=sub,
                discount_total=Decimal(0),
                tax_total=sub * Decimal("0.05"),
                delivery_fee=Decimal(30),
                grand_total=sub + sub * Decimal("0.05") + Decimal(30),
                status="CONFIRMED",
            )
            db.add(of)
            db.flush()  # Get of.order_farmer_id

            for ci, product in items:
                price = ci.unit_price_snapshot or product.price
                oi = OrderItem(
                    order_farmer_id=of.order_farmer_id,
                    product_id=ci.product_id,
                    quantity=ci.quantity,
                    unit_price_at_purchase=price,
                    line_total=price * ci.quantity,
                )
                db.add(oi)

        # ── Step 6: Payment record ──
        payment = Payment(order_id=order.order_id, status="SUCCESS", method=data.payment_method)
        db.add(payment)

        # ── Step 7: Clear cart ──
        for ci in cart_items:
            db.delete(ci)

        # ── Step 8: Commit entire transaction atomically ──
        db.commit()

    except HTTPException:
        db.rollback()
        raise
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"Order failed: {str(e)}")

    return build_order_out(order, db)

