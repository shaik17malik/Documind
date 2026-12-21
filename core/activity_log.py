import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional

from config.settings import METADATA_DIR

MAX_ACTIVITY_EVENTS = 100


class ActivityLogger:
    """Persists real document and RAG activity events to JSON on disk."""

    def __init__(self, metadata_dir: Path = METADATA_DIR):
        self.metadata_dir = Path(metadata_dir)
        self.metadata_dir.mkdir(parents=True, exist_ok=True)
        self.log_path = self.metadata_dir / "activity.json"

    def _load(self) -> Dict[str, Any]:
        if self.log_path.exists():
            try:
                with open(self.log_path, "r", encoding="utf-8") as f:
                    data = json.load(f)
                if isinstance(data, dict):
                    data.setdefault("events", [])
                    data.setdefault("total_questions", 0)
                    return data
            except (json.JSONDecodeError, OSError):
                pass
        return {"events": [], "total_questions": 0}

    def _save(self, data: Dict[str, Any]) -> None:
        with open(self.log_path, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)

    def log_event(
        self,
        event_type: str,
        title: str,
        detail: str = "",
        doc_name: Optional[str] = None,
        file_type: Optional[str] = None,
    ) -> None:
        """Append a real timestamped event (upload, indexed, question, deleted, error)."""
        data = self._load()
        event = {
            "event_type": event_type,
            "title": title,
            "detail": detail,
            "doc_name": doc_name,
            "file_type": file_type,
            "timestamp": datetime.now(timezone.utc).isoformat(),
        }
        events: List[Dict[str, Any]] = data.get("events", [])
        events.insert(0, event)
        data["events"] = events[:MAX_ACTIVITY_EVENTS]
        if event_type == "question":
            data["total_questions"] = int(data.get("total_questions", 0)) + 1
        self._save(data)

    def get_events(self, limit: int = 20) -> List[Dict[str, Any]]:
        data = self._load()
        return data.get("events", [])[:limit]

    def get_total_questions(self) -> int:
        data = self._load()
        return int(data.get("total_questions", 0))
