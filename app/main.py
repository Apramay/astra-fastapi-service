from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.api.astronauts import router as astronaut_router
from app.api.health import router as health_router
from app.api.missions import router as mission_router
from app.core.config import ConfigurationError, get_settings
from app.core.errors import AppError
from app.models.schemas import ErrorResponse

@asynccontextmanager
async def lifespan(_: FastAPI):
    get_settings()
    yield


app = FastAPI(title="Astronaut Service Layer API", version="1.0.0", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.exception_handler(AppError)
def app_error_handler(_: Request, exc: AppError) -> JSONResponse:
    payload = ErrorResponse(
        error_code=getattr(exc, "error_code", "app_error"),
        message=exc.message,
        details=exc.details,
    )
    status_code = {
        "validation_error": 400,
        "not_found": 404,
        "conflict": 409,
    }.get(payload.error_code, 400)
    return JSONResponse(status_code=status_code, content=payload.model_dump())


@app.exception_handler(ConfigurationError)
def config_error_handler(_: Request, exc: ConfigurationError) -> JSONResponse:
    payload = ErrorResponse(error_code="configuration_error", message=str(exc), details={})
    return JSONResponse(status_code=500, content=payload.model_dump())


app.include_router(health_router, prefix="/api/v1")
app.include_router(astronaut_router, prefix="/api/v1")
app.include_router(mission_router, prefix="/api/v1")
