import json
import uuid
from pathlib import Path
from datetime import datetime, timezone
from typing import Any, Dict

from .config import settings

BASE_DIR = Path(settings.storage_dir)
TRANS_DIR = BASE_DIR / "transcriptions"
SUM_DIR = BASE_DIR / "summaries"

for d in (BASE_DIR, TRANS_DIR, SUM_DIR):
	d.mkdir(parents=True, exist_ok=True)

def iso_now() -> str:
	return datetime.now(timezone.utc).isoformat()

def save_transcription(filename: str, text: str, language: str | None) -> Dict[str, Any]:
	transcription_id = str(uuid.uuid4())
	record = {
		"id": transcription_id,
		"filename": filename,
		"language": language,
		"text": text,
		"timestamp_iso": iso_now(),
	}
	out_path = TRANS_DIR / f"{transcription_id}.json"
	out_path.write_text(json.dumps(record, ensure_ascii=False, indent=2), encoding="utf-8")
	return record

def save_summary(transcription_id: str, summary: Dict[str, Any]) -> Dict[str, Any]:
	summary_id = str(uuid.uuid4())
	record = {
		"id": summary_id,
		"transcription_id": transcription_id,
		"summary": summary,
		"timestamp_iso": iso_now(),
	}
	out_path = SUM_DIR / f"{summary_id}.json"
	out_path.write_text(json.dumps(record, ensure_ascii=False, indent=2), encoding="utf-8")
	return record
