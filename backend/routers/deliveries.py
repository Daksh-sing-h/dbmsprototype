from fastapi import APIRouter, Depends, HTTPException, Header
from sqlalchemy.orm import Session
from database import get_db
from models import Delivery, DeliveryEvent, DeliveryPartner, OrderFarmer, User
from schemas import DeliveryOut, DeliveryEventOut
from jose import jwt

router = APIRouter(prefix="/api/deliveries", tags=["Deliveries"])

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


@router.get("/order/{order_farmer_id}", response_model=DeliveryOut)
def get_delivery_by_order_farmer(order_farmer_id: int, db: Session = Depends(get_db)):
    delivery = db.query(Delivery).filter(Delivery.order_farmer_id == order_farmer_id).first()
    if not delivery:
        raise HTTPException(status_code=404, detail="Delivery not found")
    partner = db.query(DeliveryPartner).filter(DeliveryPartner.partner_id == delivery.partner_id).first()
    events = db.query(DeliveryEvent).filter(DeliveryEvent.delivery_id == delivery.delivery_id).all()
    return DeliveryOut(
        delivery_id=delivery.delivery_id,
        order_farmer_id=delivery.order_farmer_id,
        scheduled_slot=delivery.scheduled_slot,
        partner_name=partner.name if partner else None,
        status=delivery.status,
        dispatched_at=delivery.dispatched_at,
        delivered_at=delivery.delivered_at,
        events=[DeliveryEventOut(
            event_id=e.event_id, status=e.status, event_time=e.event_time,
            location_text=e.location_text, notes=e.notes,
        ) for e in events],
    )


@router.get("/my", response_model=list[DeliveryOut])
def get_my_deliveries(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    from models import Order
    if user.role == "CONSUMER":
        orders = db.query(Order).filter(Order.consumer_id == user.user_id).all()
        order_ids = [o.order_id for o in orders]
        ofs = db.query(OrderFarmer).filter(OrderFarmer.order_id.in_(order_ids)).all() if order_ids else []
    elif user.role == "FARMER":
        ofs = db.query(OrderFarmer).filter(OrderFarmer.farmer_id == user.user_id).all()
    else:
        ofs = db.query(OrderFarmer).all()

    result = []
    for of in ofs:
        delivery = db.query(Delivery).filter(Delivery.order_farmer_id == of.order_farmer_id).first()
        if not delivery:
            continue
        partner = db.query(DeliveryPartner).filter(DeliveryPartner.partner_id == delivery.partner_id).first()
        events = db.query(DeliveryEvent).filter(DeliveryEvent.delivery_id == delivery.delivery_id).all()
        result.append(DeliveryOut(
            delivery_id=delivery.delivery_id,
            order_farmer_id=delivery.order_farmer_id,
            scheduled_slot=delivery.scheduled_slot,
            partner_name=partner.name if partner else None,
            status=delivery.status,
            dispatched_at=delivery.dispatched_at,
            delivered_at=delivery.delivered_at,
            events=[DeliveryEventOut(
                event_id=e.event_id, status=e.status, event_time=e.event_time,
                location_text=e.location_text, notes=e.notes,
            ) for e in events],
        ))
    return result
