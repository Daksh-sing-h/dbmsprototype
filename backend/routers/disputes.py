from fastapi import APIRouter, Depends, HTTPException, Header
from sqlalchemy.orm import Session
from database import get_db
from models import DisputeTicket, User
from schemas import DisputeOut, DisputeCreate, DisputeUpdate
from jose import jwt

router = APIRouter(prefix="/api/disputes", tags=["Disputes"])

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


@router.get("/", response_model=list[DisputeOut])
def list_disputes(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    if user.role == "ADMIN":
        disputes = db.query(DisputeTicket).all()
    else:
        disputes = db.query(DisputeTicket).filter(DisputeTicket.raised_by == user.user_id).all()
    result = []
    for d in disputes:
        raiser = db.query(User).filter(User.user_id == d.raised_by).first()
        result.append(DisputeOut(
            dispute_id=d.dispute_id, order_id=d.order_id,
            raised_by=d.raised_by, raised_by_name=raiser.name if raiser else None,
            reason=d.reason, status=d.status,
            admin_notes=d.admin_notes, created_at=d.created_at,
        ))
    return result


@router.post("/", response_model=DisputeOut)
def create_dispute(data: DisputeCreate, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    dispute = DisputeTicket(
        order_id=data.order_id,
        raised_by=user.user_id,
        reason=data.reason,
        status="OPEN",
    )
    db.add(dispute)
    db.commit()
    db.refresh(dispute)
    return DisputeOut(
        dispute_id=dispute.dispute_id, order_id=dispute.order_id,
        raised_by=dispute.raised_by, raised_by_name=user.name,
        reason=dispute.reason, status=dispute.status,
        admin_notes=dispute.admin_notes, created_at=dispute.created_at,
    )


@router.put("/{dispute_id}", response_model=DisputeOut)
def update_dispute(dispute_id: int, data: DisputeUpdate, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    dispute = db.query(DisputeTicket).filter(DisputeTicket.dispute_id == dispute_id).first()
    if not dispute:
        raise HTTPException(status_code=404, detail="Dispute not found")
    if data.status:
        dispute.status = data.status
    if data.admin_notes is not None:
        dispute.admin_notes = data.admin_notes
    db.commit()
    db.refresh(dispute)
    raiser = db.query(User).filter(User.user_id == dispute.raised_by).first()
    return DisputeOut(
        dispute_id=dispute.dispute_id, order_id=dispute.order_id,
        raised_by=dispute.raised_by, raised_by_name=raiser.name if raiser else None,
        reason=dispute.reason, status=dispute.status,
        admin_notes=dispute.admin_notes, created_at=dispute.created_at,
    )
