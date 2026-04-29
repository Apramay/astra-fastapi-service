# Astronaut Service Layer Design

## 1. Purpose

This design describes a Python backend service layer using FastAPI for managing astronaut and mission data in Astra DB, based on `requirements.md`. It uses the existing schema in `data/astronaut_schema.cql` and maps every endpoint to REQ IDs.

## 2. Inputs and References

- Requirements source: `requirements.md`
- Database schema source: `data/astronaut_schema.cql`
- Runtime configuration source: `.env`

## 3. Configuration and Environment

The service reads database connection settings from `.env`:

- `ASTRA_DB_API_ENDPOINT`
- `ASTRA_DB_APPLICATION_TOKEN`
- `ASTRA_DB_KEYSPACE`

These values are required at startup for database connectivity.

## 4. Dependency Management (Poetry)

Use Poetry to manage project dependencies and reproducible environments.

Planned dependency groups:
- Runtime:
  - `fastapi`
  - `uvicorn`
  - `astrapy`
  - `pydantic`
  - `python-dotenv`
- Dev/test:
  - `pytest`
  - `httpx`
  - `pytest-asyncio`

## 5. Data Model and Table Mapping

## 5.1 Physical Tables (from CQL schema)

### Table: `astronauts`
- Columns:
  - `name` (TEXT, primary key)
  - `dob` (DATE)
  - `birthplace` (TEXT)
  - `university_name` (TEXT)
- API resource mapping:
  - Primary resource: `Astronaut`
  - Resource identifier: `name`

### Table: `astronauts_by_mission`
- Columns:
  - `astronaut_name` (TEXT)
  - `ship_name` (TEXT)
  - `mission_name` (TEXT)
  - `mission_start_date` (TIMESTAMP)
  - `mission_end_date` (TIMESTAMP)
- Primary key:
  - Partition key: `mission_name`
  - Clustering key: `astronaut_name`
- API resource mapping:
  - Relationship resource: `MissionAssignment`
  - Mission-oriented reads: by `mission_name`

## 5.2 Logical API Resources

The requirements include mission CRUD and assignment operations. With the current schema (two tables), logical resources are represented as:

- **Astronaut**: backed by `astronauts`
- **Mission**: represented by mission-level rows in `astronauts_by_mission` grouped by `mission_name`
- **MissionAssignment**: each row in `astronauts_by_mission`

Because there is no dedicated `missions` table in the current schema, mission lifecycle data is represented via assignment rows. Mission create/update/delete semantics are handled at the `mission_name` grouping level.

## 6. API Design (FastAPI)

Base path: `/api/v1`

## 6.1 Astronaut Endpoints

1. `POST /astronauts`
   - Create astronaut record
   - REQ mapping: `REQ-001`, `REQ-014`, `REQ-016`, `REQ-017`

2. `GET /astronauts/{astronaut_name}`
   - Retrieve astronaut by identifier
   - REQ mapping: `REQ-002`, `REQ-014`, `REQ-018`

3. `GET /astronauts`
   - List astronauts
   - REQ mapping: `REQ-003`, `REQ-018`

4. `PUT /astronauts/{astronaut_name}`
   - Update astronaut
   - REQ mapping: `REQ-004`, `REQ-014`, `REQ-016`, `REQ-017`

5. `DELETE /astronauts/{astronaut_name}`
   - Delete astronaut
   - REQ mapping: `REQ-005`, `REQ-014`, `REQ-017`

## 6.2 Mission Endpoints

1. `POST /missions`
   - Create mission (logical mission record)
   - Implemented using mission metadata on mission-assignment structure
   - REQ mapping: `REQ-006`, `REQ-014`, `REQ-016`, `REQ-017`

2. `GET /missions/{mission_name}`
   - Retrieve mission by mission name
   - REQ mapping: `REQ-007`, `REQ-014`, `REQ-018`

3. `GET /missions`
   - List missions
   - REQ mapping: `REQ-008`, `REQ-018`

4. `PUT /missions/{mission_name}`
   - Update mission metadata fields
   - REQ mapping: `REQ-009`, `REQ-014`, `REQ-016`, `REQ-017`

5. `DELETE /missions/{mission_name}`
   - Delete mission and associated mission-assignment rows
   - REQ mapping: `REQ-010`, `REQ-014`, `REQ-017`

## 6.3 Mission Assignment Endpoints

1. `POST /missions/{mission_name}/astronauts`
   - Assign astronaut to mission
   - REQ mapping: `REQ-011`, `REQ-014`, `REQ-016`, `REQ-017`

2. `GET /missions/{mission_name}/astronauts`
   - List astronauts assigned to mission
   - REQ mapping: `REQ-012`, `REQ-014`, `REQ-018`

3. `DELETE /missions/{mission_name}/astronauts/{astronaut_name}`
   - Remove astronaut assignment
   - REQ mapping: `REQ-013`, `REQ-014`, `REQ-017`

## 6.4 Health Endpoint

1. `GET /health`
   - Service health check
   - REQ mapping: `REQ-015`

## 7. Request/Response Model Design

## 7.1 Core Schemas

- `AstronautCreate`
- `AstronautUpdate`
- `AstronautResponse`
- `MissionCreate`
- `MissionUpdate`
- `MissionResponse`
- `MissionAssignmentCreate`
- `MissionAssignmentResponse`
- `ErrorResponse`
- `HealthResponse`

## 7.2 Common Error Model

All non-successful responses use a shared structure:
- `error_code`: machine-readable category (for example: `validation_error`, `not_found`, `conflict`)
- `message`: human-readable summary
- `details`: optional structured validation or conflict details

This aligns with `REQ-014` and `REQ-017`.

## 8. Application Structure

Suggested package layout:

- `app/main.py` (FastAPI app bootstrap)
- `app/api/` (route modules for astronauts, missions, health)
- `app/models/` (Pydantic request/response models)
- `app/services/` (business logic layer)
- `app/repositories/` (Astra DB access layer)
- `app/core/config.py` (`.env` loading and validation)
- `tests/` (API and service tests)

## 9. Validation and Behavior Rules

- Required-field validation at API boundary for create/update payloads.
- Not-found behavior standardized across resources.
- Duplicate mission-assignment prevention for same mission and astronaut pair.
- Delete operations are idempotent from API consumer perspective via not-found behavior.

## 10. Traceability Matrix (Endpoints to Requirements)

| Endpoint | REQ IDs |
|---|---|
| `POST /astronauts` | REQ-001, REQ-014, REQ-016, REQ-017 |
| `GET /astronauts/{astronaut_name}` | REQ-002, REQ-014, REQ-018 |
| `GET /astronauts` | REQ-003, REQ-018 |
| `PUT /astronauts/{astronaut_name}` | REQ-004, REQ-014, REQ-016, REQ-017 |
| `DELETE /astronauts/{astronaut_name}` | REQ-005, REQ-014, REQ-017 |
| `POST /missions` | REQ-006, REQ-014, REQ-016, REQ-017 |
| `GET /missions/{mission_name}` | REQ-007, REQ-014, REQ-018 |
| `GET /missions` | REQ-008, REQ-018 |
| `PUT /missions/{mission_name}` | REQ-009, REQ-014, REQ-016, REQ-017 |
| `DELETE /missions/{mission_name}` | REQ-010, REQ-014, REQ-017 |
| `POST /missions/{mission_name}/astronauts` | REQ-011, REQ-014, REQ-016, REQ-017 |
| `GET /missions/{mission_name}/astronauts` | REQ-012, REQ-014, REQ-018 |
| `DELETE /missions/{mission_name}/astronauts/{astronaut_name}` | REQ-013, REQ-014, REQ-017 |
| `GET /health` | REQ-015 |

## 11. Non-Goals in This Design

- No deployment topology or infrastructure details
- No authentication/authorization mechanism details
- No low-level driver/session lifecycle implementation details
