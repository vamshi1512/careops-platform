from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.api.deps import get_cache, get_db_session
from app.schemas.appointment import AppointmentCreate, AppointmentRead
from app.services.appointments import PatientNotFoundError, create_appointment, list_appointments
from app.services.cache import RedisCache

router = APIRouter(prefix="/appointments", tags=["appointments"])


@router.get("", response_model=list[AppointmentRead])
def list_appointments_endpoint(
    db: Session = Depends(get_db_session),
    cache: RedisCache = Depends(get_cache),
) -> list[dict[str, object]]:
    return list_appointments(db, cache)


@router.post("", response_model=AppointmentRead, status_code=status.HTTP_201_CREATED)
def create_appointment_endpoint(
    appointment_in: AppointmentCreate,
    db: Session = Depends(get_db_session),
    cache: RedisCache = Depends(get_cache),
) -> object:
    try:
        appointment = create_appointment(db, appointment_in, cache)
    except PatientNotFoundError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)) from exc

    return {
        "id": appointment.id,
        "patient_id": appointment.patient_id,
        "patient_name": f"{appointment.patient.first_name} {appointment.patient.last_name}",
        "scheduled_at": appointment.scheduled_at,
        "status": appointment.status,
        "notes": appointment.notes,
        "created_at": appointment.created_at,
    }
