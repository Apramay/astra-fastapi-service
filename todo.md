# Astronaut Service Layer TODO

This checklist breaks the project into implementable tasks based on `requirements.md`, `design.md`, and `OpenAPI.yaml`.

Status legend:
- `[ ]` Not started
- `[x]` Complete

---

## 1) Project Setup and Tooling

- [ ] **TODO-001** Initialize Poetry project metadata and lockfile (`pyproject.toml`, `poetry.lock`).
  - Maps to: REQ-018
- [ ] **TODO-002** Add runtime dependencies (`fastapi`, `uvicorn`, `astrapy`, `pydantic`, `python-dotenv`) via Poetry.
  - Maps to: REQ-018
- [ ] **TODO-003** Add test dependencies (`pytest`, `httpx`, `pytest-asyncio`) via Poetry.
  - Maps to: REQ-017, REQ-018
- [x] **TODO-004** Create package structure: `app/main.py`, `app/api/`, `app/models/`, `app/services/`, `app/repositories/`, `app/core/`, `tests/`.
  - Maps to: REQ-018

## 2) Configuration and App Bootstrap

- [x] **TODO-005** Implement `.env` configuration loader in `app/core/config.py` for:
  - `ASTRA_DB_API_ENDPOINT`
  - `ASTRA_DB_APPLICATION_TOKEN`
  - `ASTRA_DB_KEYSPACE`
  - Maps to: REQ-015, REQ-018
- [x] **TODO-006** Validate required environment variables at startup with clear failure messages.
  - Maps to: REQ-016, REQ-017
- [x] **TODO-007** Create FastAPI application entrypoint in `app/main.py` and register all routers under `/api/v1`.
  - Maps to: REQ-018
- [x] **TODO-008** Add `/health` endpoint (`GET /health`) returning stable health payload.
  - Maps to: REQ-015

## 3) Data Access Layer (Astra DB)

- [x] **TODO-009** Implement Astra client/session initialization module using values from config.
  - Maps to: REQ-015, REQ-018
- [x] **TODO-010** Implement astronauts repository for table `astronauts`:
  - create, get-by-name, list, update, delete
  - Maps to: REQ-001, REQ-002, REQ-003, REQ-004, REQ-005
- [x] **TODO-011** Implement mission-assignment repository for table `astronauts_by_mission`:
  - create assignment, list by mission, delete assignment, list mission names, delete by mission
  - Maps to: REQ-006, REQ-007, REQ-008, REQ-009, REQ-010, REQ-011, REQ-012, REQ-013
- [x] **TODO-012** Implement duplicate-assignment detection for `(mission_name, astronaut_name)`.
  - Maps to: REQ-011, REQ-016, REQ-017

## 4) API Schemas and Validation Models

- [x] **TODO-013** Implement Pydantic schemas: `AstronautCreate`, `AstronautUpdate`, `AstronautResponse`.
  - Maps to: REQ-001, REQ-002, REQ-003, REQ-004, REQ-016
- [x] **TODO-014** Implement Pydantic schemas: `MissionCreate`, `MissionUpdate`, `MissionResponse`.
  - Maps to: REQ-006, REQ-007, REQ-008, REQ-009, REQ-016
- [x] **TODO-015** Implement Pydantic schemas: `MissionAssignmentCreate`, `MissionAssignmentResponse`.
  - Maps to: REQ-011, REQ-012, REQ-013, REQ-016
- [x] **TODO-016** Implement common schemas: `ErrorResponse`, `HealthResponse`.
  - Maps to: REQ-014, REQ-015, REQ-017
- [x] **TODO-017** Enforce request validation constraints and disallow unexpected fields where required.
  - Maps to: REQ-014, REQ-016

## 5) Service Layer (Business Rules)

- [x] **TODO-018** Implement astronaut service methods for create/read/list/update/delete orchestration.
  - Maps to: REQ-001, REQ-002, REQ-003, REQ-004, REQ-005
- [x] **TODO-019** Implement mission service methods for create/read/list/update/delete using mission grouping semantics.
  - Maps to: REQ-006, REQ-007, REQ-008, REQ-009, REQ-010
- [x] **TODO-020** Implement mission-assignment service methods for assign/list/remove.
  - Maps to: REQ-011, REQ-012, REQ-013
- [x] **TODO-021** Add cross-entity existence checks before assignment creation.
  - Maps to: REQ-011, REQ-016
- [x] **TODO-022** Standardize outcome handling for write operations (success/failure with structured error mapping).
  - Maps to: REQ-014, REQ-017

## 6) API Routes (FastAPI Endpoints)

### Astronaut Endpoints
- [x] **TODO-023** Implement `POST /astronauts`.
  - Maps to: REQ-001, REQ-014, REQ-016, REQ-017
- [x] **TODO-024** Implement `GET /astronauts/{astronaut_name}`.
  - Maps to: REQ-002, REQ-014, REQ-018
- [x] **TODO-025** Implement `GET /astronauts`.
  - Maps to: REQ-003, REQ-018
- [x] **TODO-026** Implement `PUT /astronauts/{astronaut_name}`.
  - Maps to: REQ-004, REQ-014, REQ-016, REQ-017
- [x] **TODO-027** Implement `DELETE /astronauts/{astronaut_name}`.
  - Maps to: REQ-005, REQ-014, REQ-017

### Mission Endpoints
- [x] **TODO-028** Implement `POST /missions`.
  - Maps to: REQ-006, REQ-014, REQ-016, REQ-017
- [x] **TODO-029** Implement `GET /missions/{mission_name}`.
  - Maps to: REQ-007, REQ-014, REQ-018
- [x] **TODO-030** Implement `GET /missions`.
  - Maps to: REQ-008, REQ-018
- [x] **TODO-031** Implement `PUT /missions/{mission_name}`.
  - Maps to: REQ-009, REQ-014, REQ-016, REQ-017
- [x] **TODO-032** Implement `DELETE /missions/{mission_name}`.
  - Maps to: REQ-010, REQ-014, REQ-017

### Mission Assignment Endpoints
- [x] **TODO-033** Implement `POST /missions/{mission_name}/astronauts`.
  - Maps to: REQ-011, REQ-014, REQ-016, REQ-017
- [x] **TODO-034** Implement `GET /missions/{mission_name}/astronauts`.
  - Maps to: REQ-012, REQ-014, REQ-018
- [x] **TODO-035** Implement `DELETE /missions/{mission_name}/astronauts/{astronaut_name}`.
  - Maps to: REQ-013, REQ-014, REQ-017

## 7) Error Handling and Response Consistency

- [x] **TODO-036** Implement centralized exception handling for validation, not-found, and conflict errors.
  - Maps to: REQ-014, REQ-017
- [x] **TODO-037** Ensure all endpoints return `ErrorResponse` shape for non-success responses.
  - Maps to: REQ-014, REQ-017
- [x] **TODO-038** Ensure consistent success response shapes for list and single-resource endpoints.
  - Maps to: REQ-018

## 8) Test Suite

- [ ] **TODO-039** Add unit tests for schema validation and model parsing.
  - Maps to: REQ-016, REQ-017
- [x] **TODO-040** Add service-layer unit tests for astronaut CRUD logic.
  - Maps to: REQ-001, REQ-002, REQ-003, REQ-004, REQ-005, REQ-017
- [x] **TODO-041** Add service-layer unit tests for mission CRUD logic.
  - Maps to: REQ-006, REQ-007, REQ-008, REQ-009, REQ-010, REQ-017
- [x] **TODO-042** Add service-layer unit tests for assignment workflows.
  - Maps to: REQ-011, REQ-012, REQ-013, REQ-016, REQ-017
- [x] **TODO-043** Add API tests for all OpenAPI paths and expected status codes.
  - Maps to: REQ-001 through REQ-015, REQ-018
- [x] **TODO-044** Add negative tests for validation/not-found/conflict across resource types.
  - Maps to: REQ-014, REQ-016, REQ-017
- [x] **TODO-045** Add health endpoint test coverage.
  - Maps to: REQ-015

## 9) OpenAPI and Documentation Alignment

- [x] **TODO-046** Verify implemented routes match `OpenAPI.yaml` path/method signatures exactly.
  - Maps to: REQ-018
- [ ] **TODO-047** Verify each endpoint handler includes REQ-ID traceability note in code comments/docstrings.
  - Maps to: REQ-018
- [ ] **TODO-048** Reconcile any implementation response differences back into `OpenAPI.yaml`.
  - Maps to: REQ-014, REQ-018

## 10) Definition of Done Checklist

- [ ] **TODO-049** All endpoints in `OpenAPI.yaml` are implemented and tested.
- [ ] **TODO-050** All REQ IDs in `requirements.md` are covered by at least one test.
- [ ] **TODO-051** Error responses are uniform and validated in automated tests.
- [x] **TODO-052** `todo.md` checklist updated to reflect completed work.

