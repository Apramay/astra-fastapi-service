from __future__ import annotations

from app.core.errors import ConflictError, NotFoundError, ValidationError
from app.models.schemas import (
    AstronautCreate,
    AstronautUpdate,
    MissionAssignmentCreate,
    MissionCreate,
    MissionUpdate,
)
from app.repositories.astra import AstraRepository


class DomainService:
    def __init__(self, repository: AstraRepository) -> None:
        self.repository = repository

    # Astronauts
    def create_astronaut(self, payload: AstronautCreate) -> dict:
        try:
            return self.repository.create_astronaut(payload.model_dump())
        except ValueError as exc:
            raise ConflictError("Astronaut already exists.") from exc

    def get_astronaut(self, astronaut_name: str) -> dict:
        row = self.repository.get_astronaut(astronaut_name)
        if not row:
            raise NotFoundError(
                "Astronaut not found.",
                details={"resource": "astronaut", "id": astronaut_name},
            )
        return row

    def list_astronauts(self) -> list[dict]:
        return self.repository.list_astronauts()

    def update_astronaut(self, astronaut_name: str, payload: AstronautUpdate) -> dict:
        if not payload.model_dump(exclude_none=True):
            raise ValidationError("At least one field must be provided for update.")
        row = self.repository.update_astronaut(
            astronaut_name, payload.model_dump(exclude_none=True)
        )
        if not row:
            raise NotFoundError(
                "Astronaut not found.",
                details={"resource": "astronaut", "id": astronaut_name},
            )
        return row

    def delete_astronaut(self, astronaut_name: str) -> None:
        deleted = self.repository.delete_astronaut(astronaut_name)
        if not deleted:
            raise NotFoundError(
                "Astronaut not found.",
                details={"resource": "astronaut", "id": astronaut_name},
            )

    # Missions
    def create_mission(self, payload: MissionCreate) -> dict:
        try:
            return self.repository.create_mission(payload.model_dump())
        except ValueError as exc:
            raise ConflictError("Mission already exists.") from exc

    def get_mission(self, mission_name: str) -> dict:
        row = self.repository.get_mission(mission_name)
        if not row:
            raise NotFoundError(
                "Mission not found.",
                details={"resource": "mission", "id": mission_name},
            )
        return row

    def list_missions(self) -> list[dict]:
        return self.repository.list_missions()

    def update_mission(self, mission_name: str, payload: MissionUpdate) -> dict:
        if not payload.model_dump(exclude_none=True):
            raise ValidationError("At least one field must be provided for update.")
        row = self.repository.update_mission(
            mission_name, payload.model_dump(exclude_none=True)
        )
        if not row:
            raise NotFoundError(
                "Mission not found.",
                details={"resource": "mission", "id": mission_name},
            )
        return row

    def delete_mission(self, mission_name: str) -> None:
        deleted = self.repository.delete_mission(mission_name)
        if not deleted:
            raise NotFoundError(
                "Mission not found.",
                details={"resource": "mission", "id": mission_name},
            )

    # Assignments
    def assign_astronaut(self, mission_name: str, payload: MissionAssignmentCreate) -> dict:
        self.get_mission(mission_name)
        self.get_astronaut(payload.astronaut_name)
        try:
            return self.repository.create_assignment(mission_name, payload.model_dump())
        except ValueError as exc:
            raise ConflictError("Duplicate mission assignment.") from exc

    def list_assignments(self, mission_name: str) -> list[dict]:
        self.get_mission(mission_name)
        return self.repository.list_assignments(mission_name)

    def remove_assignment(self, mission_name: str, astronaut_name: str) -> None:
        deleted = self.repository.delete_assignment(mission_name, astronaut_name)
        if not deleted:
            raise NotFoundError(
                "Assignment not found.",
                details={
                    "resource": "mission_assignment",
                    "mission_name": mission_name,
                    "astronaut_name": astronaut_name,
                },
            )
