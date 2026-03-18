from datetime import UTC, datetime

from pydantic import BaseModel, ConfigDict, Field, field_validator


class AppointmentCreate(BaseModel):
    patient_id: int = Field(..., gt=0)
    scheduled_at: datetime
    status: str = Field(default="scheduled", min_length=3, max_length=32)
    notes: str | None = Field(default=None, max_length=500)

    @field_validator("scheduled_at")
    @classmethod
    def validate_scheduled_at(cls, value: datetime) -> datetime:
        if value.tzinfo is None or value.tzinfo.utcoffset(value) is None:
            raise ValueError("scheduled_at must include timezone information")
        if value <= datetime.now(UTC):
            raise ValueError("scheduled_at must be in the future")
        return value


class AppointmentRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    patient_id: int
    patient_name: str
    scheduled_at: datetime
    status: str
    notes: str | None
    created_at: datetime
