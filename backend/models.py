from pydantic import BaseModel, Field
from typing import List, Optional

class TranscriptionResult(BaseModel):
	id: str
	filename: str
	language: Optional[str] = None
	text: str
	timestamp_iso: str

class SummarySections(BaseModel):
	key_points: List[str] = Field(default_factory=list)
	action_items: List[str] = Field(default_factory=list)
	decisions: List[str] = Field(default_factory=list)
	next_steps: List[str] = Field(default_factory=list)

class SummaryResult(BaseModel):
	id: str
	transcription_id: str
	summary: SummarySections
	timestamp_iso: str

class SummarizeRequest(BaseModel):
	transcription_text: str
	style: str = "concise"
	transcription_id: Optional[str] = None
