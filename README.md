# Interview Note Assistant

Record audio, transcribe it, and auto-summarize with GPT for quick review notes.

## Features
- Browser audio recording (no installs)
- FastAPI backend for upload, transcription, and summarization
- OpenAI Whisper/gpt-4o-transcribe for transcription
- GPT summary with bullets: key points, actions, decisions, next steps
- Local JSON storage for transcripts/summaries

## Setup
1. Create a virtualenv and install dependencies:
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```
2. Copy env and set your OpenAI key:
```bash
cp .env.example .env
# edit .env to add OPENAI_API_KEY
```

## Run
Start the backend:
```bash
uvicorn backend.main:app --reload --port 8000
```
Open the frontend by serving the `frontend/` folder with a static server (or open `index.html` directly). Example with Python:
```bash
python3 -m http.server 5500 -d frontend
```
Then visit http://localhost:5500

## File Structure
- backend/: FastAPI app and storage
- frontend/: Static HTML/JS/CSS
- storage/: Saved transcripts and summaries (gitignored)

## Notes
- Audio is recorded as WebM/Opus from the browser; backend converts/streams to OpenAI.
- Ensure your network allows uploading audio files to the backend.
