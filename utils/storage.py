from __future__ import annotations

import json
import sqlite3
from pathlib import Path
from datetime import datetime, date, time, timezone
from typing import Any, Dict


def now_iso() -> str:
    return datetime.now(timezone.utc).astimezone().isoformat(timespec="seconds")


def _json_default(o: Any):
    # date/datetime/time 등은 isoformat으로 저장
    if isinstance(o, (datetime, date, time)):
        return o.isoformat()
    # Path 등도 문자열로
    if isinstance(o, Path):
        return str(o)
    # 그 외는 타입명으로 fallback (필요 시 더 확장)
    return str(o)


def append_jsonl(log_dir: str, filename: str, payload: Dict[str, Any]) -> None:
    Path(log_dir).mkdir(parents=True, exist_ok=True)
    path = Path(log_dir) / filename

    payload = {
        "_ts": now_iso(),
        **payload,
    }

    with path.open("a", encoding="utf-8") as f:
        f.write(json.dumps(payload, ensure_ascii=False, default=_json_default) + "\n")


def append_sqlite_run(
    db_path: str,
    payload: Dict[str, Any],
) -> None:
    db_file = Path(db_path)
    db_file.parent.mkdir(parents=True, exist_ok=True)

    req_json = json.dumps(payload.get("request", {}), ensure_ascii=False, default=_json_default)
    normalized_json = json.dumps(payload.get("normalized", {}), ensure_ascii=False, default=_json_default)
    result_json = json.dumps(payload.get("result", {}), ensure_ascii=False, default=_json_default)

    conn = sqlite3.connect(str(db_file))
    try:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS fortune_runs (
              id INTEGER PRIMARY KEY AUTOINCREMENT,
              created_at TEXT NOT NULL,
              request_id TEXT NOT NULL,
              model TEXT NOT NULL,
              request_json TEXT NOT NULL,
              normalized_json TEXT NOT NULL,
              result_json TEXT NOT NULL,
              raw_text TEXT
            )
            """
        )
        conn.execute(
            """
            INSERT INTO fortune_runs (
              created_at,
              request_id,
              model,
              request_json,
              normalized_json,
              result_json,
              raw_text
            ) VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (
                now_iso(),
                str(payload.get("request_id", "")),
                str(payload.get("model", "")),
                req_json,
                normalized_json,
                result_json,
                str(payload.get("raw_text", "")),
            ),
        )
        conn.commit()
    finally:
        conn.close()
