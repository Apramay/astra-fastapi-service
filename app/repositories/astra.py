from __future__ import annotations

import os
from datetime import date, datetime, timezone
from typing import Any

from astrapy import DataAPIClient
from astrapy.data_types import DataAPIDate, DataAPITimestamp

from app.core.config import get_settings


class AstraRepository:
    def __init__(self) -> None:
        # Local dev environments can inject corporate/system HTTP proxies that
        # block Astra Data API calls. Clear them for direct Astra connectivity.
        for key in (
            "HTTP_PROXY",
            "HTTPS_PROXY",
            "ALL_PROXY",
            "http_proxy",
            "https_proxy",
            "all_proxy",
        ):
            os.environ.pop(key, None)

        settings = get_settings()
        client = DataAPIClient(settings.astra_db_application_token)
        self.database = client.get_database(
            settings.astra_db_api_endpoint,
            keyspace=settings.astra_db_keyspace,
        )
        self.astronauts_table = self.database.get_table("astronauts")
        self.missions_table = self.database.get_table("astronauts_by_mission")

    # astronauts
    def create_astronaut(self, payload: dict[str, Any]) -> dict[str, Any]:
        self.astronauts_table.insert_one(self._normalize_dates(payload))
        return payload

    def get_astronaut(self, astronaut_name: str) -> dict[str, Any] | None:
        row = self.astronauts_table.find_one({"name": astronaut_name})
        return self._normalize_output(row) if row else None

    def list_astronauts(self) -> list[dict[str, Any]]:
        rows = list(self.astronauts_table.find({}))
        return [self._normalize_output(row) for row in rows]

    def update_astronaut(
        self, astronaut_name: str, updates: dict[str, Any]
    ) -> dict[str, Any] | None:
        existing = self.get_astronaut(astronaut_name)
        if not existing:
            return None
        payload = self._normalize_dates(updates)
        if payload:
            self.astronauts_table.update_one({"name": astronaut_name}, {"$set": payload})
        return self.get_astronaut(astronaut_name)

    def delete_astronaut(self, astronaut_name: str) -> bool:
        result = self.astronauts_table.delete_one({"name": astronaut_name})
        if result and getattr(result, "deleted_count", 0) > 0:
            self.missions_table.delete_many({"astronaut_name": astronaut_name})
            return True
        return False

    # logical missions
    def create_mission(self, payload: dict[str, Any]) -> dict[str, Any]:
        mission_name = payload["mission_name"]
        if self.get_mission(mission_name):
            raise ValueError("exists")
        placeholder = {
            "mission_name": mission_name,
            "astronaut_name": "__mission__",
            "ship_name": payload.get("ship_name"),
            "mission_start_date": payload.get("mission_start_date"),
            "mission_end_date": payload.get("mission_end_date"),
        }
        self.missions_table.insert_one(self._normalize_dates(placeholder))
        return self._to_mission(placeholder)

    def get_mission(self, mission_name: str) -> dict[str, Any] | None:
        placeholder = self.missions_table.find_one(
            {"mission_name": mission_name, "astronaut_name": "__mission__"}
        )
        if placeholder:
            return self._to_mission(self._normalize_output(placeholder))

        # For mission data loaded from CSV without placeholder row
        any_assignment = self.missions_table.find_one({"mission_name": mission_name})
        if any_assignment:
            return self._to_mission(self._normalize_output(any_assignment))
        return None

    def list_missions(self) -> list[dict[str, Any]]:
        rows = list(self.missions_table.find({}))
        by_mission: dict[str, dict[str, Any]] = {}
        for row in rows:
            row = self._normalize_output(row)
            mission_name = row["mission_name"]
            if mission_name not in by_mission:
                by_mission[mission_name] = self._to_mission(row)
            if row.get("astronaut_name") == "__mission__":
                by_mission[mission_name] = self._to_mission(row)
        return sorted(by_mission.values(), key=lambda x: x["mission_name"])

    def update_mission(
        self, mission_name: str, updates: dict[str, Any]
    ) -> dict[str, Any] | None:
        if not self.get_mission(mission_name):
            return None
        payload = self._normalize_dates(updates)
        if payload:
            # Update all rows for mission so ship/times remain consistent
            self.missions_table.update_many({"mission_name": mission_name}, {"$set": payload})
        return self.get_mission(mission_name)

    def delete_mission(self, mission_name: str) -> bool:
        result = self.missions_table.delete_many({"mission_name": mission_name})
        return bool(result and getattr(result, "deleted_count", 0) > 0)

    # assignments
    def create_assignment(self, mission_name: str, payload: dict[str, Any]) -> dict[str, Any]:
        row = {
            "mission_name": mission_name,
            "astronaut_name": payload["astronaut_name"],
            "ship_name": payload.get("ship_name"),
            "mission_start_date": payload.get("mission_start_date"),
            "mission_end_date": payload.get("mission_end_date"),
        }
        self.missions_table.insert_one(self._normalize_dates(row))
        return row

    def list_assignments(self, mission_name: str) -> list[dict[str, Any]]:
        rows = list(self.missions_table.find({"mission_name": mission_name}))
        output = []
        for row in rows:
            row = self._normalize_output(row)
            if row.get("astronaut_name") == "__mission__":
                continue
            output.append(row)
        return sorted(output, key=lambda x: x["astronaut_name"])

    def delete_assignment(self, mission_name: str, astronaut_name: str) -> bool:
        result = self.missions_table.delete_one(
            {"mission_name": mission_name, "astronaut_name": astronaut_name}
        )
        return bool(result and getattr(result, "deleted_count", 0) > 0)

    @staticmethod
    def _normalize_dates(payload: dict[str, Any]) -> dict[str, Any]:
        normalized = dict(payload)
        for key, value in list(normalized.items()):
            if isinstance(value, date) and not isinstance(value, datetime):
                normalized[key] = value.isoformat()
            elif isinstance(value, datetime):
                normalized[key] = value.isoformat()
        return normalized

    @staticmethod
    def _normalize_output(payload: dict[str, Any]) -> dict[str, Any]:
        cleaned = dict(payload)
        cleaned.pop("_id", None)
        for key, value in list(cleaned.items()):
            if isinstance(value, DataAPIDate):
                cleaned[key] = value.to_date()
            elif isinstance(value, DataAPITimestamp):
                cleaned[key] = value.to_datetime(tz=timezone.utc)
        return cleaned

    @staticmethod
    def _to_mission(row: dict[str, Any]) -> dict[str, Any]:
        return {
            "mission_name": row["mission_name"],
            "ship_name": row.get("ship_name"),
            "mission_start_date": row.get("mission_start_date"),
            "mission_end_date": row.get("mission_end_date"),
        }
