from fastapi import APIRouter, Depends, HTTPException, Header
from sqlalchemy.orm import Session
from database import get_db
from models import User, Address
from schemas import UserOut, UserUpdate, AddressOut, BankDetailOut
from models import UserPrivateBankDetail
from jose import jwt

router = APIRouter(prefix="/api/users", tags=["Users"])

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


@router.get("/me", response_model=UserOut)
def get_me(user: User = Depends(get_current_user)):
    return user


@router.put("/me", response_model=UserOut)
def update_me(data: UserUpdate, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    if data.name:
        user.name = data.name
    if data.phone:
        user.phone = data.phone
    if data.photo_url:
        user.photo_url = data.photo_url
    db.commit()
    db.refresh(user)
    return user


@router.get("/me/address", response_model=AddressOut)
def get_primary_address(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    addr = db.query(Address).filter(Address.user_id == user.user_id).first()
    if not addr:
        raise HTTPException(status_code=404, detail="No address found")
    return addr


@router.put("/me/address", response_model=AddressOut)
def update_address(data: dict, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    addr = db.query(Address).filter(Address.user_id == user.user_id).first()
    if addr:
        if "city" in data:
            addr.city = data["city"]
        if "line1" in data:
            addr.line1 = data["line1"]
        if "state" in data:
            addr.state = data["state"]
        if "pincode" in data:
            addr.pincode = data["pincode"]
    else:
        addr = Address(
            user_id=user.user_id,
            type="HOME",
            line1=data.get("line1", "N/A"),
            city=data.get("city"),
            state=data.get("state"),
            pincode=data.get("pincode"),
        )
        db.add(addr)
    db.commit()
    db.refresh(addr)
    return addr


@router.get("/me/addresses", response_model=list[AddressOut])
def get_addresses(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return db.query(Address).filter(Address.user_id == user.user_id).all()


@router.get("/me/bank", response_model=BankDetailOut)
def get_bank(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    bank = db.query(UserPrivateBankDetail).filter(UserPrivateBankDetail.user_id == user.user_id).first()
    if not bank:
        raise HTTPException(status_code=404, detail="No bank details found")
    return bank


@router.get("/all", response_model=list[UserOut])
def get_all_users(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    if user.role != "ADMIN":
        # Allow all roles to see users list for the demo
        pass
    return db.query(User).all()
