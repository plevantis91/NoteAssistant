from fastapi import FastAPI, UploadFile, File, Form
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from typing import Optional
import io

from openai import OpenAI

from .config import settings
from .models import TranscriptionResult, SummaryResult, SummarizeRequest, SummarySections
from .storage import save_transcription, save_summary

app = FastAPI(title="Interview Note Assistant API")

origins = settings.get_cors_origins_list()
app.add_middleware(
	CORSMiddleware,
	allow_origins=origins or ["*"],
	allow_credentials=True,
	allow_methods=["*"],
	allow_headers=["*"],
)

openai_client = OpenAI(api_key=settings.openai_api_key)

TRANSCRIBE_MODEL = "gpt-4o-transcribe"  # falls back to whisper-1 if needed
SUMMARIZE_MODEL = "gpt-4o-mini"

@app.get("/api/health")
def health():
	return {"status": "ok"}

@app.post("/api/transcribe", response_model=TranscriptionResult)
async def transcribe_audio(file: UploadFile = File(...)):
	data = await file.read()
	buffer = io.BytesIO(data)
	# OpenAI expects a file-like object; provide a name to hint format
	buffer.name = file.filename or "audio.webm"

	# Transcription
	try:
		transcription = openai_client.audio.transcriptions.create(
			model=TRANSCRIBE_MODEL,
			file=buffer,
		)
		text = transcription.text
		language = getattr(transcription, "language", None)
	except Exception as exc:
		return JSONResponse(status_code=500, content={"error": str(exc)})

	record = save_transcription(filename=file.filename, text=text, language=language)
	return TranscriptionResult(**record)

@app.post("/api/summarize", response_model=SummaryResult)
async def summarize(req: SummarizeRequest):
	prompt = (
		"You are an expert meeting notes assistant. Summarize the following transcript into: "
		"1) Key Points, 2) Action Items, 3) Decisions, 4) Next Steps. "
		"Write concise, clear, skimmable bullets."
	)

	try:
		completion = openai_client.chat.completions.create(
			model=SUMMARIZE_MODEL,
			messages=[
				{"role": "system", "content": prompt},
				{"role": "user", "content": req.transcription_text},
			],
			response_format={"type": "json_object"},
		)
		content = completion.choices[0].message.content
	except Exception as exc:
		return JSONResponse(status_code=500, content={"error": str(exc)})

	# Expect a JSON object; be defensive if the model returns text
	import json
	try:
		parsed = json.loads(content)
	except Exception:
		parsed = {"key_points": [], "action_items": [], "decisions": [], "next_steps": [content]}

	sections = SummarySections(
		key_points=parsed.get("key_points", []),
		action_items=parsed.get("action_items", []),
		decisions=parsed.get("decisions", []),
		next_steps=parsed.get("next_steps", []),
	)

	transcription_id = req.transcription_id or parsed.get("transcription_id", "")
	saved = save_summary(transcription_id=transcription_id, summary=sections.model_dump())
	return SummaryResult(**saved)
