import pytest

from app.core.errors import ConflictError, NotFoundError, ValidationError
from app.models.schemas import (
    AstronautCreate,
    AstronautUpdate,
    MissionAssignmentCreate,
    MissionCreate,
    MissionUpdate,
)
from app.repositories.memory import InMemoryRepository
from app.services.domain import DomainService


@pytest.fixture
def service() -> DomainService:
    return DomainService(InMemoryRepository())


def test_create_and_get_astronaut(service: DomainService) -> None:
    created = service.create_astronaut(
        AstronautCreate(
            name="Chris Hadfield",
            dob="1959-08-29",
            birthplace="Sarnia, Ontario",
            university_name="Royal Military College",
        )
    )
    assert created["name"] == "Chris Hadfield"
    assert service.get_astronaut("Chris Hadfield")["birthplace"] == "Sarnia, Ontario"


def test_update_astronaut_validates_empty_payload(service: DomainService) -> None:
    service.create_astronaut(
        AstronautCreate(
            name="John Glenn",
            dob="1921-07-18",
            birthplace="Cambridge, Ohio",
            university_name="Muskingum University",
        )
    )
    with pytest.raises(ValidationError):
        service.update_astronaut("John Glenn", AstronautUpdate())


def test_duplicate_assignment_conflict(service: DomainService) -> None:
    service.create_astronaut(
        AstronautCreate(
            name="Yuri Gagarin",
            dob="1934-03-09",
            birthplace="Klushino",
            university_name="N.E. Zhukovsky Air Force Academy",
        )
    )
    service.create_mission(MissionCreate(mission_name="Vostok 1"))
    payload = MissionAssignmentCreate(astronaut_name="Yuri Gagarin")
    service.assign_astronaut("Vostok 1", payload)
    with pytest.raises(ConflictError):
        service.assign_astronaut("Vostok 1", payload)


def test_missing_resources_raise_not_found(service: DomainService) -> None:
    with pytest.raises(NotFoundError):
        service.get_mission("Missing Mission")
    with pytest.raises(NotFoundError):
        service.remove_assignment("Missing", "Nobody")
