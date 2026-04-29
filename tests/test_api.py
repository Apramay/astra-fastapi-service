from fastapi.testclient import TestClient


def test_health(client: TestClient) -> None:
    response = client.get("/api/v1/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_astronaut_crud(client: TestClient) -> None:
    create_payload = {
        "name": "Mae Jemison",
        "dob": "1956-10-17",
        "birthplace": "Decatur, Alabama",
        "university_name": "Stanford University",
    }

    create_response = client.post("/api/v1/astronauts", json=create_payload)
    assert create_response.status_code == 201
    assert create_response.json()["name"] == "Mae Jemison"

    get_response = client.get("/api/v1/astronauts/Mae Jemison")
    assert get_response.status_code == 200
    assert get_response.json()["birthplace"] == "Decatur, Alabama"

    list_response = client.get("/api/v1/astronauts")
    assert list_response.status_code == 200
    assert len(list_response.json()["items"]) == 1

    update_response = client.put(
        "/api/v1/astronauts/Mae Jemison",
        json={"birthplace": "Chicago, Illinois"},
    )
    assert update_response.status_code == 200
    assert update_response.json()["birthplace"] == "Chicago, Illinois"

    delete_response = client.delete("/api/v1/astronauts/Mae Jemison")
    assert delete_response.status_code == 204

    missing_response = client.get("/api/v1/astronauts/Mae Jemison")
    assert missing_response.status_code == 404


def test_mission_and_assignment_flow(client: TestClient) -> None:
    astronaut = {
        "name": "Neil Armstrong",
        "dob": "1930-08-05",
        "birthplace": "Wapakoneta, Ohio",
        "university_name": "Purdue University",
    }
    client.post("/api/v1/astronauts", json=astronaut)

    mission = {
        "mission_name": "Apollo 11",
        "ship_name": "Saturn V",
    }
    create_mission = client.post("/api/v1/missions", json=mission)
    assert create_mission.status_code == 201

    assign = client.post(
        "/api/v1/missions/Apollo 11/astronauts",
        json={"astronaut_name": "Neil Armstrong", "ship_name": "Saturn V"},
    )
    assert assign.status_code == 201
    assert assign.json()["astronaut_name"] == "Neil Armstrong"

    list_assignments = client.get("/api/v1/missions/Apollo 11/astronauts")
    assert list_assignments.status_code == 200
    assert len(list_assignments.json()["items"]) == 1

    remove = client.delete("/api/v1/missions/Apollo 11/astronauts/Neil Armstrong")
    assert remove.status_code == 204

    delete_mission = client.delete("/api/v1/missions/Apollo 11")
    assert delete_mission.status_code == 204


def test_conflict_and_validation_errors(client: TestClient) -> None:
    astronaut = {
        "name": "Sally Ride",
        "dob": "1951-05-26",
        "birthplace": "Los Angeles, California",
        "university_name": "Stanford University",
    }
    assert client.post("/api/v1/astronauts", json=astronaut).status_code == 201

    duplicate = client.post("/api/v1/astronauts", json=astronaut)
    assert duplicate.status_code == 409
    assert duplicate.json()["error_code"] == "conflict"

    bad_update = client.put("/api/v1/astronauts/Sally Ride", json={})
    assert bad_update.status_code == 400
    assert bad_update.json()["error_code"] == "validation_error"
