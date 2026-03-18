from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.api.deps import get_cache, get_db_session
from app.schemas.patient import PatientCreate, PatientRead
from app.services.cache import RedisCache
from app.services.patients import DuplicatePatientError, create_patient, get_patient, list_patients

router = APIRouter(prefix="/patients", tags=["patients"])


@router.get("", response_model=list[PatientRead])
def list_patients_endpoint(
    db: Session = Depends(get_db_session),
    cache: RedisCache = Depends(get_cache),
) -> list[dict[str, object]]:
    return list_patients(db, cache)


@router.get("/{patient_id}", response_model=PatientRead)
def get_patient_endpoint(
    patient_id: int,
    db: Session = Depends(get_db_session),
    cache: RedisCache = Depends(get_cache),
) -> dict[str, object]:
    patient = get_patient(db, patient_id, cache)
    if patient is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Patient not found")
    return patient


@router.post("", response_model=PatientRead, status_code=status.HTTP_201_CREATED)
def create_patient_endpoint(
    patient_in: PatientCreate,
    db: Session = Depends(get_db_session),
    cache: RedisCache = Depends(get_cache),
) -> object:
    try:
        return create_patient(db, patient_in, cache)
    except DuplicatePatientError as exc:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(exc)) from exc
