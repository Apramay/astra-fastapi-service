from functools import lru_cache

from app.repositories.astra import AstraRepository
from app.services.domain import DomainService


@lru_cache(maxsize=1)
def get_repository() -> AstraRepository:
    return AstraRepository()


def get_domain_service() -> DomainService:
    return DomainService(get_repository())
