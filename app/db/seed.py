from datetime import UTC, date, datetime

from redis import Redis
from sqlalchemy import select

from app.core.config import Settings, get_settings
from app.db.session import build_engine, build_session_factory, create_tables
from app.models import Appointment, Patient

SEED_PATIENTS = [
    {
        "first_name": "Maya",
        "last_name": "Lopez",
        "email": "maya.lopez@example-health.local",
        "date_of_birth": date(1988, 2, 14),
        "phone_number": "+1-555-0100",
    },
    {
        "first_name": "Jordan",
        "last_name": "Patel",
        "email": "jordan.patel@example-health.local",
        "date_of_birth": date(1992, 7, 9),
        "phone_number": "+1-555-0101",
    },
]

SEED_APPOINTMENTS = [
    {
        "patient_email": "maya.lopez@example-health.local",
        "scheduled_at": datetime(2030, 6, 15, 9, 0, tzinfo=UTC),
        "status": "scheduled",
        "notes": "Routine diabetes management follow-up",
    },
    {
        "patient_email": "jordan.patel@example-health.local",
        "scheduled_at": datetime(2030, 6, 15, 11, 30, tzinfo=UTC),
        "status": "scheduled",
        "notes": "Cardiology telehealth consultation",
    },
]


def seed_database(settings: Settings | None = None) -> None:
    settings = settings or get_settings()
    engine = build_engine(settings)
    session_factory = build_session_factory(engine)

    create_tables(engine)

    with session_factory() as session:
        patients_by_email: dict[str, Patient] = {}

        for patient_data in SEED_PATIENTS:
            patient = session.scalar(select(Patient).where(Patient.email == patient_data["email"]))
            if patient is None:
                patient = Patient(**patient_data)
                session.add(patient)
                session.flush()
            patients_by_email[patient.email] = patient

        for appointment_data in SEED_APPOINTMENTS:
            patient = patients_by_email[appointment_data["patient_email"]]
            existing = session.scalar(
                select(Appointment).where(
                    Appointment.patient_id == patient.id,
                    Appointment.scheduled_at == appointment_data["scheduled_at"],
                )
            )
            if existing is None:
                session.add(
                    Appointment(
                        patient_id=patient.id,
                        scheduled_at=appointment_data["scheduled_at"],
                        status=appointment_data["status"],
                        notes=appointment_data["notes"],
                    )
                )

        session.commit()

    try:
        redis_client = Redis.from_url(settings.redis_url, decode_responses=True)
        redis_client.delete("patients:list", "appointments:list")
        redis_client.close()
    except Exception:
        pass
    finally:
        engine.dispose()


def main() -> None:
    seed_database()
    print("Seed data applied successfully.")


if __name__ == "__main__":
    main()
