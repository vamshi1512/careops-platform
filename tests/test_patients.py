def _patient_payload(email: str = "maya.lopez@example.com") -> dict[str, object]:
    return {
        "first_name": "Maya",
        "last_name": "Lopez",
        "email": email,
        "date_of_birth": "1988-02-14",
        "phone_number": "+1-555-0100",
    }


def test_create_list_and_get_patient(client) -> None:
    create_response = client.post("/patients", json=_patient_payload())

    assert create_response.status_code == 201
    created_patient = create_response.json()

    list_response = client.get("/patients")
    assert list_response.status_code == 200
    assert len(list_response.json()) == 1

    get_response = client.get(f"/patients/{created_patient['id']}")
    assert get_response.status_code == 200
    assert get_response.json()["email"] == "maya.lopez@example.com"


def test_duplicate_patient_email_returns_conflict(client) -> None:
    payload = _patient_payload(email="duplicate@example.com")

    first_response = client.post("/patients", json=payload)
    second_response = client.post("/patients", json=payload)

    assert first_response.status_code == 201
    assert second_response.status_code == 409
