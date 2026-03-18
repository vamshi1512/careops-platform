from datetime import UTC, datetime, timedelta


def _create_patient(client) -> int:
    response = client.post(
        "/patients",
        json={
            "first_name": "Jordan",
            "last_name": "Patel",
            "email": "jordan.patel@example.com",
            "date_of_birth": "1992-07-09",
            "phone_number": "+1-555-0101",
        },
    )
    return response.json()["id"]


def test_create_and_list_appointments(client) -> None:
    patient_id = _create_patient(client)
    scheduled_at = (datetime.now(UTC) + timedelta(days=1)).isoformat()

    create_response = client.post(
        "/appointments",
        json={
            "patient_id": patient_id,
            "scheduled_at": scheduled_at,
            "status": "scheduled",
            "notes": "Routine follow-up",
        },
    )

    assert create_response.status_code == 201
    assert create_response.json()["patient_name"] == "Jordan Patel"

    list_response = client.get("/appointments")
    assert list_response.status_code == 200
    assert len(list_response.json()) == 1


def test_create_appointment_for_missing_patient_returns_not_found(client) -> None:
    scheduled_at = (datetime.now(UTC) + timedelta(days=1)).isoformat()

    response = client.post(
        "/appointments",
        json={
            "patient_id": 9999,
            "scheduled_at": scheduled_at,
            "status": "scheduled",
            "notes": "Should fail",
        },
    )

    assert response.status_code == 404
