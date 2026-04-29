from fastapi import APIRouter, Depends, Response, status

from app.models.schemas import AstronautCreate, AstronautResponse, AstronautUpdate
from app.services.dependencies import get_domain_service
from app.services.domain import DomainService

router = APIRouter(prefix="/astronauts", tags=["Astronauts"])


@router.post("", response_model=AstronautResponse, status_code=status.HTTP_201_CREATED)
def create_astronaut(
    payload: AstronautCreate, service: DomainService = Depends(get_domain_service)
) -> AstronautResponse:
    return AstronautResponse.model_validate(service.create_astronaut(payload))


@router.get("/{astronaut_name}", response_model=AstronautResponse)
def get_astronaut(
    astronaut_name: str, service: DomainService = Depends(get_domain_service)
) -> AstronautResponse:
    return AstronautResponse.model_validate(service.get_astronaut(astronaut_name))


@router.get("", response_model=dict[str, list[AstronautResponse]])
def list_astronauts(
    service: DomainService = Depends(get_domain_service),
) -> dict[str, list[AstronautResponse]]:
    rows = [AstronautResponse.model_validate(item) for item in service.list_astronauts()]
    return {"items": rows}


@router.put("/{astronaut_name}", response_model=AstronautResponse)
def update_astronaut(
    astronaut_name: str,
    payload: AstronautUpdate,
    service: DomainService = Depends(get_domain_service),
) -> AstronautResponse:
    return AstronautResponse.model_validate(
        service.update_astronaut(astronaut_name, payload)
    )


@router.delete("/{astronaut_name}", status_code=status.HTTP_204_NO_CONTENT)
def delete_astronaut(
    astronaut_name: str, service: DomainService = Depends(get_domain_service)
) -> Response:
    service.delete_astronaut(astronaut_name)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
