from __future__ import annotations

from datetime import date, datetime
from typing import Any

from pydantic import BaseModel, ConfigDict, Field


class HealthResponse(BaseModel):
    status: str = "ok"


class ErrorResponse(BaseModel):
    error_code: str
    message: str
    details: dict[str, Any] = Field(default_factory=dict)


class AstronautCreate(BaseModel):
    name: str
    dob: date
    birthplace: str
    university_name: str


class AstronautUpdate(BaseModel):
    model_config = ConfigDict(extra="forbid")
    dob: date | None = None
    birthplace: str | None = None
    university_name: str | None = None


class AstronautResponse(BaseModel):
    name: str
    dob: date
    birthplace: str
    university_name: str


class MissionCreate(BaseModel):
    mission_name: str
    ship_name: str | None = None
    mission_start_date: datetime | None = None
    mission_end_date: datetime | None = None


class MissionUpdate(BaseModel):
    model_config = ConfigDict(extra="forbid")
    ship_name: str | None = None
    mission_start_date: datetime | None = None
    mission_end_date: datetime | None = None


class MissionResponse(BaseModel):
    mission_name: str
    ship_name: str | None = None
    mission_start_date: datetime | None = None
    mission_end_date: datetime | None = None


class MissionAssignmentCreate(BaseModel):
    astronaut_name: str
    ship_name: str | None = None
    mission_start_date: datetime | None = None
    mission_end_date: datetime | None = None


class MissionAssignmentResponse(BaseModel):
    mission_name: str
    astronaut_name: str
    ship_name: str | None = None
    mission_start_date: datetime | None = None
    mission_end_date: datetime | None = None
