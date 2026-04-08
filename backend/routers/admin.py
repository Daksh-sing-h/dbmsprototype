from fastapi import APIRouter, Depends, HTTPException, Header
from sqlalchemy.orm import Session
from database import get_db
from models import User, FarmerProfile, Product
from schemas import FarmerProfileOut, UserOut
from jose import jwt
from pydantic import BaseModel
from typing import Optional

router = APIRouter(prefix="/api/admin", tags=["Admin"])

SECRET_KEY = "farm2table-secret-key-change-in-production"
ALGORITHM = "HS256"


def get_admin_user(authorization: str = Header(None), db: Session = Depends(get_db)):
    """Dependency that ensures the current user is an admin."""
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Not authenticated")
    token = authorization.split(" ")[1]
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        user_id = payload.get("user_id")
        user = db.query(User).filter(User.user_id == user_id).first()
        if not user:
            raise HTTPException(status_code=401, detail="User not found")
        if user.role != "ADMIN":
            raise HTTPException(status_code=403, detail="Admin access required")
        return user
    except HTTPException:
        raise
    except Exception:
        raise HTTPException(status_code=401, detail="Invalid token")


# ── Response model for farmer with user details ──
class FarmerDetailOut(BaseModel):
    farmer_id: int
    farmer_name: str
    email: Optional[str] = None
    phone: Optional[str] = None
    nearest_warehouse_location: Optional[str] = None
    farm_size: Optional[float] = None
    verified: Optional[bool] = None
    verification_status: Optional[str] = None
    created_at: Optional[str] = None
    total_products: int = 0

    class Config:
        from_attributes = True


class VerifyFarmerRequest(BaseModel):
    action: str  # "VERIFY" or "REJECT"


class AdminStatsOut(BaseModel):
    total_users: int
    total_farmers: int
    pending_farmers: int
    verified_farmers: int
    rejected_farmers: int
    total_products: int


# ── Get admin dashboard stats ──
@router.get("/stats", response_model=AdminStatsOut)
def get_admin_stats(admin: User = Depends(get_admin_user), db: Session = Depends(get_db)):
    total_users = db.query(User).count()
    total_farmers = db.query(FarmerProfile).count()
    pending_farmers = db.query(FarmerProfile).filter(
        (FarmerProfile.verified == False) | (FarmerProfile.verified == None)
    ).filter(
        (FarmerProfile.verification_status == "PENDING") | (FarmerProfile.verification_status == None)
    ).count()
    verified_farmers = db.query(FarmerProfile).filter(FarmerProfile.verified == True).count()
    rejected_farmers = db.query(FarmerProfile).filter(FarmerProfile.verification_status == "REJECTED").count()
    total_products = db.query(Product).count()

    return AdminStatsOut(
        total_users=total_users,
        total_farmers=total_farmers,
        pending_farmers=pending_farmers,
        verified_farmers=verified_farmers,
        rejected_farmers=rejected_farmers,
        total_products=total_products,
    )


# ── List all farmers with details ──
@router.get("/farmers", response_model=list[FarmerDetailOut])
def list_all_farmers(
    status: str = None,
    admin: User = Depends(get_admin_user),
    db: Session = Depends(get_db),
):
    q = db.query(FarmerProfile)
    if status == "PENDING":
        q = q.filter(
            (FarmerProfile.verified == False) | (FarmerProfile.verified == None)
        ).filter(
            (FarmerProfile.verification_status == "PENDING") | (FarmerProfile.verification_status == None)
        )
    elif status == "VERIFIED":
        q = q.filter(FarmerProfile.verified == True)
    elif status == "REJECTED":
        q = q.filter(FarmerProfile.verification_status == "REJECTED")

    farmers = q.all()
    result = []
    for f in farmers:
        user = db.query(User).filter(User.user_id == f.farmer_id).first()
        product_count = db.query(Product).filter(Product.farmer_id == f.farmer_id).count()
        result.append(FarmerDetailOut(
            farmer_id=f.farmer_id,
            farmer_name=f.farmer_name,
            email=user.email if user else None,
            phone=user.phone if user else None,
            nearest_warehouse_location=f.nearest_warehouse_location,
            farm_size=float(f.farm_size) if f.farm_size else None,
            verified=f.verified,
            verification_status=f.verification_status,
            created_at=str(user.created_at) if user and user.created_at else None,
            total_products=product_count,
        ))
    return result


# ── Verify or reject a farmer ──
@router.put("/farmers/{farmer_id}/verify")
def verify_farmer(
    farmer_id: int,
    req: VerifyFarmerRequest,
    admin: User = Depends(get_admin_user),
    db: Session = Depends(get_db),
):
    farmer = db.query(FarmerProfile).filter(FarmerProfile.farmer_id == farmer_id).first()
    if not farmer:
        raise HTTPException(status_code=404, detail="Farmer not found")

    if req.action == "VERIFY":
        farmer.verified = True
        farmer.verification_status = "VERIFIED"
        message = f"Farmer '{farmer.farmer_name}' has been verified successfully."
    elif req.action == "REJECT":
        farmer.verified = False
        farmer.verification_status = "REJECTED"
        message = f"Farmer '{farmer.farmer_name}' has been rejected."
    else:
        raise HTTPException(status_code=400, detail="Action must be 'VERIFY' or 'REJECT'")

    db.commit()
    db.refresh(farmer)

    return {"message": message, "farmer_id": farmer_id, "verification_status": farmer.verification_status}


# ── Get all users ──
@router.get("/users", response_model=list[UserOut])
def list_all_users(admin: User = Depends(get_admin_user), db: Session = Depends(get_db)):
    return db.query(User).all()
