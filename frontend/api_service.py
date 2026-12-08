import os
from pathlib import Path
from typing import Any

import requests

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in __import__("sys").path:
    __import__("sys").path.insert(0, str(PROJECT_ROOT))

from integrations import database


class APIService:
    """Best-effort API adapter for future backend endpoints.

    No endpoint paths are assumed here. Existing local project data is read
    directly so the frontend remains useful until backend routes are provided.
    """

    def __init__(self) -> None:
        self.base_url = os.getenv("BACKEND_BASE_URL", "").rstrip("/")
        self.timeout = float(os.getenv("BACKEND_TIMEOUT_SECONDS", "20"))

    def health(self) -> dict[str, Any]:
        if not self.base_url:
            return {"connected": False, "source": "local"}
        try:
            response = requests.get(f"{self.base_url}/", timeout=5)
            return {"connected": response.ok, "source": "api", "status_code": response.status_code}
        except requests.RequestException:
            return {"connected": False, "source": "api"}

    def list_enquiries(self, limit: int = 100) -> list[dict]:
        return database.list_enquiries(limit)

    def get_enquiry(self, enquiry_id: str) -> dict | None:
        return database.get_enquiry(enquiry_id)

    def list_documents(self) -> list[dict]:
        return database.list_documents()

