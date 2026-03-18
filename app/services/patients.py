from typing import Any

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.models.patient import Patient
from app.schemas.patient import PatientCreate
from app.services.cache import RedisCache

PATIENTS_CACHE_KEY = "patients:list"


class DuplicatePatientError(Exception):
    """Raised when a patient email already exists."""


def _patient_payload(patient: Patient) -> dict[str, Any]:
    return {
        "id": patient.id,
        "first_name": patient.first_name,
        "last_name": patient.last_name,
        "email": patient.email,
        "date_of_birth": patient.date_of_birth.isoformat(),
        "phone_number": patient.phone_number,
        "created_at": patient.created_at.isoformat(),
    }


def list_patients(session: Session, cache: RedisCache) -> list[dict[str, Any]]:
    cached = cache.get_json(PATIENTS_CACHE_KEY)
    if cached is not None:
        return cached

    patients = session.scalars(select(Patient).order_by(Patient.id)).all()
    payload = [_patient_payload(patient) for patient in patients]
    cache.set_json(PATIENTS_CACHE_KEY, payload)
    return payload


def get_patient(session: Session, patient_id: int, cache: RedisCache) -> dict[str, Any] | None:
    cache_key = f"patient:{patient_id}"
    cached = cache.get_json(cache_key)
    if cached is not None:
        return cached

    patient = session.get(Patient, patient_id)
    if patient is None:
        return None

    payload = _patient_payload(patient)
    cache.set_json(cache_key, payload)
    return payload


def create_patient(session: Session, patient_in: PatientCreate, cache: RedisCache) -> Patient:
    patient = Patient(**patient_in.model_dump())
    session.add(patient)

    try:
        session.commit()
    except IntegrityError as exc:
        session.rollback()
        raise DuplicatePatientError("Patient with this email already exists") from exc

    session.refresh(patient)
    cache.delete(PATIENTS_CACHE_KEY)
    return patient
