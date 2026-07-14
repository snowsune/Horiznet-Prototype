"""Serverside storage

"""

from __future__ import annotations

import json
import os
from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from pathlib import Path


@dataclass
class LogMeta:
    id: str
    size: int
    updated_at: str
    # Optional client-supplied hint?
    label: str | None = None


class EncryptedLogStore:
    def __init__(self, root: Path) -> None:
        self.root = root
        self.root.mkdir(parents=True, exist_ok=True)

    def _blob_path(self, log_id: str) -> Path:
        # Flatten ids to a single path segment; reject traversal.
        safe = Path(log_id).name
        if safe != log_id or not log_id:
            raise ValueError("invalid log id")
        return self.root / f"{safe}.bin"

    def _meta_path(self, log_id: str) -> Path:
        safe = Path(log_id).name
        return self.root / f"{safe}.json"

    def put(self, log_id: str, ciphertext: bytes, label: str | None = None) -> LogMeta:
        blob = self._blob_path(log_id)
        meta = LogMeta(
            id=log_id,
            size=len(ciphertext),
            updated_at=datetime.now(timezone.utc).isoformat(),
            label=label,
        )
        blob.write_bytes(ciphertext)
        self._meta_path(log_id).write_text(json.dumps(asdict(meta)), encoding="utf-8")
        return meta

    def get(self, log_id: str) -> bytes | None:
        path = self._blob_path(log_id)
        if not path.is_file():
            return None
        return path.read_bytes()

    def get_meta(self, log_id: str) -> LogMeta | None:
        path = self._meta_path(log_id)
        if not path.is_file():
            return None
        data = json.loads(path.read_text(encoding="utf-8"))
        return LogMeta(**data)

    def list_all(self) -> list[LogMeta]:
        metas: list[LogMeta] = []
        for path in sorted(self.root.glob("*.json")):
            data = json.loads(path.read_text(encoding="utf-8"))
            metas.append(LogMeta(**data))
        return metas

    def delete(self, log_id: str) -> bool:
        blob = self._blob_path(log_id)
        meta = self._meta_path(log_id)
        existed = blob.is_file() or meta.is_file()
        blob.unlink(missing_ok=True)
        meta.unlink(missing_ok=True)
        return existed


def default_store() -> EncryptedLogStore:
    root = Path(os.environ.get("HORIZNET_DATA", "./data")) / "logs"
    return EncryptedLogStore(root)
