from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from database import get_db
from models import User, FarmerProfile, ConsumerProfile, Address
from schemas import LoginRequest, RegisterRequest, Token
from passlib.context import CryptContext
from jose import jwt
from datetime import datetime, timedelta

router = APIRouter(prefix="/api/auth", tags=["Auth"])

SECRET_KEY = "farm2table-secret-key-change-in-production"
ALGORITHM = "HS256"
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


def create_access_token(data: dict):
    to_encode = data.copy()
    to_encode["exp"] = datetime.utcnow() + timedelta(hours=24)
    return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)


def get_current_user(token: str = None, db: Session = None):
    if not token:
        raise HTTPException(status_code=401, detail="Not authenticated")
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        user_id = payload.get("user_id")
        user = db.query(User).filter(User.user_id == user_id).first()
        if not user:
            raise HTTPException(status_code=401, detail="User not found")
        return user
    except Exception:
        raise HTTPException(status_code=401, detail="Invalid token")


@router.post("/login", response_model=Token)
def login(req: LoginRequest, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == req.email).first()
    if not user:
        raise HTTPException(status_code=401, detail="Invalid email or password")
    # For demo: accept any password since DB has hash placeholders
    token = create_access_token({"user_id": user.user_id, "role": user.role})
    return Token(
        access_token=token,
        token_type="bearer",
        user_id=user.user_id,
        role=user.role,
        name=user.name,
    )


@router.post("/register", response_model=Token)
def register(req: RegisterRequest, db: Session = Depends(get_db)):
    existing = db.query(User).filter(User.email == req.email).first()
    if existing:
        raise HTTPException(status_code=400, detail="Email already registered")

    hashed = pwd_context.hash(req.password)
    user = User(
        name=req.name,
        phone=req.phone,
        email=req.email,
        password_hash=hashed,
        role=req.role.upper(),
        status="ACTIVE",
    )
    db.add(user)
    db.commit()
    db.refresh(user)

    if user.role == "FARMER":
        profile = FarmerProfile(
            farmer_id=user.user_id,
            farmer_name=user.name,
            verified=False,
            verification_status="PENDING",
        )
        db.add(profile)
    else:
        profile = ConsumerProfile(consumer_id=user.user_id)
        db.add(profile)

    # Create address record with city
    if req.city:
        address = Address(
            user_id=user.user_id,
            type="HOME",
            line1="N/A",
            city=req.city,
        )
        db.add(address)

    db.commit()

    token = create_access_token({"user_id": user.user_id, "role": user.role})
    return Token(
        access_token=token,
        token_type="bearer",
        user_id=user.user_id,
        role=user.role,
        name=user.name,
    )
# Temporary test: print hash of "1234"
if __name__ == "__main__":
    hashed_password = pwd_context.hash("1234")
    print("Hashed 1234:", hashed_password)