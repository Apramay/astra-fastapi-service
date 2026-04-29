from fastapi import APIRouter, Depends, Response, status

from app.models.schemas import (
    MissionAssignmentCreate,
    MissionAssignmentResponse,
    MissionCreate,
    MissionResponse,
    MissionUpdate,
)
from app.services.dependencies import get_domain_service
from app.services.domain import DomainService

router = APIRouter(prefix="/missions", tags=["Missions"])


@router.post("", response_model=MissionResponse, status_code=status.HTTP_201_CREATED)
def create_mission(
    payload: MissionCreate, service: DomainService = Depends(get_domain_service)
) -> MissionResponse:
    return MissionResponse.model_validate(service.create_mission(payload))


@router.get("/{mission_name}", response_model=MissionResponse)
def get_mission(
    mission_name: str, service: DomainService = Depends(get_domain_service)
) -> MissionResponse:
    return MissionResponse.model_validate(service.get_mission(mission_name))


@router.get("", response_model=dict[str, list[MissionResponse]])
def list_missions(
    service: DomainService = Depends(get_domain_service),
) -> dict[str, list[MissionResponse]]:
    rows = [MissionResponse.model_validate(item) for item in service.list_missions()]
    return {"items": rows}


@router.put("/{mission_name}", response_model=MissionResponse)
def update_mission(
    mission_name: str,
    payload: MissionUpdate,
    service: DomainService = Depends(get_domain_service),
) -> MissionResponse:
    return MissionResponse.model_validate(service.update_mission(mission_name, payload))


@router.delete("/{mission_name}", status_code=status.HTTP_204_NO_CONTENT)
def delete_mission(
    mission_name: str, service: DomainService = Depends(get_domain_service)
) -> Response:
    service.delete_mission(mission_name)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.post(
    "/{mission_name}/astronauts",
    response_model=MissionAssignmentResponse,
    status_code=status.HTTP_201_CREATED,
    tags=["MissionAssignments"],
)
def assign_astronaut(
    mission_name: str,
    payload: MissionAssignmentCreate,
    service: DomainService = Depends(get_domain_service),
) -> MissionAssignmentResponse:
    return MissionAssignmentResponse.model_validate(
        service.assign_astronaut(mission_name, payload)
    )


@router.get(
    "/{mission_name}/astronauts",
    response_model=dict[str, list[MissionAssignmentResponse]],
    tags=["MissionAssignments"],
)
def list_mission_astronauts(
    mission_name: str, service: DomainService = Depends(get_domain_service)
) -> dict[str, list[MissionAssignmentResponse]]:
    rows = [
        MissionAssignmentResponse.model_validate(item)
        for item in service.list_assignments(mission_name)
    ]
    return {"items": rows}


@router.delete(
    "/{mission_name}/astronauts/{astronaut_name}",
    status_code=status.HTTP_204_NO_CONTENT,
    tags=["MissionAssignments"],
)
def remove_mission_astronaut(
    mission_name: str,
    astronaut_name: str,
    service: DomainService = Depends(get_domain_service),
) -> Response:
    service.remove_assignment(mission_name, astronaut_name)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
