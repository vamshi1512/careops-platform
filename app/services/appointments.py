from typing import Any

from sqlalchemy import select
from sqlalchemy.orm import Session, joinedload

from app.models.appointment import Appointment
from app.models.patient import Patient
from app.schemas.appointment import AppointmentCreate
from app.services.cache import RedisCache

APPOINTMENTS_CACHE_KEY = "appointments:list"


class PatientNotFoundError(Exception):
    """Raised when an appointment references a missing patient."""


def _appointment_payload(appointment: Appointment) -> dict[str, Any]:
    patient_name = f"{appointment.patient.first_name} {appointment.patient.last_name}"
    return {
        "id": appointment.id,
        "patient_id": appointment.patient_id,
        "patient_name": patient_name,
        "scheduled_at": appointment.scheduled_at.isoformat(),
        "status": appointment.status,
        "notes": appointment.notes,
        "created_at": appointment.created_at.isoformat(),
    }


def list_appointments(session: Session, cache: RedisCache) -> list[dict[str, Any]]:
    cached = cache.get_json(APPOINTMENTS_CACHE_KEY)
    if cached is not None:
        return cached

    appointments = session.scalars(
        select(Appointment)
        .options(joinedload(Appointment.patient))
        .order_by(Appointment.scheduled_at)
    ).all()
    payload = [_appointment_payload(appointment) for appointment in appointments]
    cache.set_json(APPOINTMENTS_CACHE_KEY, payload)
    return payload


def create_appointment(
    session: Session,
    appointment_in: AppointmentCreate,
    cache: RedisCache,
) -> Appointment:
    patient = session.get(Patient, appointment_in.patient_id)
    if patient is None:
        raise PatientNotFoundError("Patient was not found")

    appointment = Appointment(**appointment_in.model_dump())
    session.add(appointment)
    session.commit()
    session.refresh(appointment)
    appointment.patient = patient
    cache.delete(APPOINTMENTS_CACHE_KEY)
    return appointment
