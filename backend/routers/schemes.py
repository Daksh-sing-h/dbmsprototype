from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from database import get_db
from models import GovernmentScheme, CropAdvisory
from schemas import SchemeOut, AdvisoryOut

router = APIRouter(prefix="/api/schemes", tags=["Schemes & Advisories"])


@router.get("/government", response_model=list[SchemeOut])
def list_schemes(db: Session = Depends(get_db)):
    return db.query(GovernmentScheme).all()


@router.get("/government/{scheme_id}", response_model=SchemeOut)
def get_scheme(scheme_id: int, db: Session = Depends(get_db)):
    scheme = db.query(GovernmentScheme).filter(GovernmentScheme.scheme_id == scheme_id).first()
    if not scheme:
        from fastapi import HTTPException
        raise HTTPException(status_code=404, detail="Scheme not found")
    return scheme


@router.get("/advisories", response_model=list[AdvisoryOut])
def list_advisories(db: Session = Depends(get_db)):
    return db.query(CropAdvisory).all()


@router.get("/advisories/{advisory_id}", response_model=AdvisoryOut)
def get_advisory(advisory_id: int, db: Session = Depends(get_db)):
    advisory = db.query(CropAdvisory).filter(CropAdvisory.advisory_id == advisory_id).first()
    if not advisory:
        from fastapi import HTTPException
        raise HTTPException(status_code=404, detail="Advisory not found")
    return advisory
