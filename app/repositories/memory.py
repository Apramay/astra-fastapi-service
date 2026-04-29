from __future__ import annotations

from copy import deepcopy
from datetime import date, datetime


class InMemoryRepository:
    def __init__(self) -> None:
        self.astronauts: dict[str, dict] = {}
        self.assignments: dict[tuple[str, str], dict] = {}

    # astronauts
    def create_astronaut(self, payload: dict) -> dict:
        key = payload["name"]
        if key in self.astronauts:
            raise ValueError("exists")
        self.astronauts[key] = deepcopy(payload)
        return deepcopy(self.astronauts[key])

    def get_astronaut(self, astronaut_name: str) -> dict | None:
        row = self.astronauts.get(astronaut_name)
        return deepcopy(row) if row else None

    def list_astronauts(self) -> list[dict]:
        return [deepcopy(v) for _, v in sorted(self.astronauts.items())]

    def update_astronaut(self, astronaut_name: str, updates: dict) -> dict | None:
        row = self.astronauts.get(astronaut_name)
        if not row:
            return None
        row.update({k: v for k, v in updates.items() if v is not None})
        return deepcopy(row)

    def delete_astronaut(self, astronaut_name: str) -> bool:
        deleted = self.astronauts.pop(astronaut_name, None) is not None
        if deleted:
            for key in list(self.assignments.keys()):
                _, astronaut_key = key
                if astronaut_key == astronaut_name:
                    del self.assignments[key]
        return deleted

    # mission logical resource
    def create_mission(self, payload: dict) -> dict:
        mission_name = payload["mission_name"]
        if any(key[0] == mission_name for key in self.assignments):
            raise ValueError("exists")
        placeholder = {
            "mission_name": mission_name,
            "astronaut_name": "__mission__",
            "ship_name": payload.get("ship_name"),
            "mission_start_date": payload.get("mission_start_date"),
            "mission_end_date": payload.get("mission_end_date"),
        }
        self.assignments[(mission_name, "__mission__")] = placeholder
        return self._to_mission(placeholder)

    def get_mission(self, mission_name: str) -> dict | None:
        row = self.assignments.get((mission_name, "__mission__"))
        if not row:
            return None
        return self._to_mission(row)

    def list_missions(self) -> list[dict]:
        missions: list[dict] = []
        for (mission_name, astronaut_name), row in self.assignments.items():
            if astronaut_name == "__mission__":
                missions.append(self._to_mission(row))
        return sorted(missions, key=lambda x: x["mission_name"])

    def update_mission(self, mission_name: str, updates: dict) -> dict | None:
        row = self.assignments.get((mission_name, "__mission__"))
        if not row:
            return None
        for k, v in updates.items():
            if v is not None:
                row[k] = v
        return self._to_mission(row)

    def delete_mission(self, mission_name: str) -> bool:
        found = False
        for key in list(self.assignments.keys()):
            if key[0] == mission_name:
                found = True
                del self.assignments[key]
        return found

    # assignments
    def create_assignment(self, mission_name: str, payload: dict) -> dict:
        astronaut_name = payload["astronaut_name"]
        key = (mission_name, astronaut_name)
        if key in self.assignments:
            raise ValueError("exists")
        row = {
            "mission_name": mission_name,
            "astronaut_name": astronaut_name,
            "ship_name": payload.get("ship_name"),
            "mission_start_date": payload.get("mission_start_date"),
            "mission_end_date": payload.get("mission_end_date"),
        }
        self.assignments[key] = row
        return deepcopy(row)

    def list_assignments(self, mission_name: str) -> list[dict]:
        items = []
        for (mission_key, astronaut_name), row in self.assignments.items():
            if mission_key != mission_name or astronaut_name == "__mission__":
                continue
            items.append(deepcopy(row))
        return sorted(items, key=lambda x: x["astronaut_name"])

    def delete_assignment(self, mission_name: str, astronaut_name: str) -> bool:
        return self.assignments.pop((mission_name, astronaut_name), None) is not None

    @staticmethod
    def _to_mission(row: dict) -> dict:
        return {
            "mission_name": row["mission_name"],
            "ship_name": row.get("ship_name"),
            "mission_start_date": row.get("mission_start_date"),
            "mission_end_date": row.get("mission_end_date"),
        }
