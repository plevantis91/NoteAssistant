const recordBtn = document.getElementById('recordBtn');
const stopBtn = document.getElementById('stopBtn');
const uploadBtn = document.getElementById('uploadBtn');
const statusEl = document.getElementById('status');
const transcriptEl = document.getElementById('transcript');
const summaryEl = document.getElementById('summary');

let mediaRecorder = null;
let chunks = [];
let lastTranscript = null;

const API_BASE = 'http://localhost:8000';

function setStatus(text) {
	statusEl.textContent = text || '';
}

recordBtn.addEventListener('click', async () => {
	try {
		const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
		chunks = [];
		mediaRecorder = new MediaRecorder(stream, { mimeType: 'audio/webm' });
		mediaRecorder.ondataavailable = e => { if (e.data.size > 0) chunks.push(e.data); };
		mediaRecorder.onstop = () => {
			uploadBtn.disabled = chunks.length === 0;
		};
		mediaRecorder.start();
		setStatus('Recording...');
		recordBtn.disabled = true;
		stopBtn.disabled = false;
		uploadBtn.disabled = true;
	} catch (err) {
		console.error(err);
		setStatus('Microphone access denied or unavailable.');
	}
});

stopBtn.addEventListener('click', () => {
	if (mediaRecorder && mediaRecorder.state !== 'inactive') {
		mediaRecorder.stop();
		setStatus('Recording stopped. Ready to upload.');
	}
	recordBtn.disabled = false;
	stopBtn.disabled = true;
});

uploadBtn.addEventListener('click', async () => {
	if (!chunks.length) return;
	setStatus('Uploading and transcribing...');
	uploadBtn.disabled = true;
	const blob = new Blob(chunks, { type: 'audio/webm' });
	const form = new FormData();
	form.append('file', blob, 'recording.webm');
	try {
		const res = await fetch(`${API_BASE}/api/transcribe`, { method: 'POST', body: form });
		if (!res.ok) throw new Error('Transcription failed');
		const data = await res.json();
		lastTranscript = data;
		transcriptEl.textContent = data.text || '';
		setStatus('Transcribed. Summarizing...');

		const sumRes = await fetch(`${API_BASE}/api/summarize`, {
			method: 'POST',
			headers: { 'Content-Type': 'application/json' },
			body: JSON.stringify({ transcription_text: data.text, style: 'concise', transcription_id: data.id })
		});
		if (!sumRes.ok) throw new Error('Summarization failed');
		const summary = await sumRes.json();
		renderSummary(summary.summary);
		setStatus('Done.');
	} catch (err) {
		console.error(err);
		setStatus(err.message || 'Something went wrong.');
	} finally {
		uploadBtn.disabled = false;
	}
});

function renderSummary(summary) {
	if (!summary) { summaryEl.textContent = ''; return; }
	const { key_points = [], action_items = [], decisions = [], next_steps = [] } = summary;
	summaryEl.innerHTML = `
		<div class="section"><h3>Key Points</h3>${renderList(key_points)}</div>
		<div class="section"><h3>Action Items</h3>${renderList(action_items)}</div>
		<div class="section"><h3>Decisions</h3>${renderList(decisions)}</div>
		<div class="section"><h3>Next Steps</h3>${renderList(next_steps)}</div>
	`;
}

function renderList(items) {
	if (!items || !items.length) return '<p class="empty">None</p>';
	return `<ul>${items.map(i => `<li>${escapeHtml(i)}</li>`).join('')}</ul>`;
}

function escapeHtml(s) {
	return String(s)
		.replaceAll('&', '&amp;')
		.replaceAll('<', '&lt;')
		.replaceAll('>', '&gt;')
		.replaceAll('"', '&quot;')
		.replaceAll("'", '&#39;');
}
