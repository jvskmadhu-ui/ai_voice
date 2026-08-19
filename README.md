# Ava — AI Voice Assistant

A voice-first Flask web assistant. Your browser handles speech recognition and spoken responses; the Flask API handles conversations.

## Run

```powershell
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python run.py
```

Open `http://127.0.0.1:5000`, create an account, allow microphone access, then press the microphone button. Chrome and Edge have the best voice-recognition support. You can type messages in any browser.

Try: `what time is it`, `what is the date`, or `calculate 25 * 8`.

## Deployment

The app runs through Waitress (not Flask debug mode). Before public deployment, set `SECRET_KEY` to a long random value and set `COOKIE_SECURE=true` behind HTTPS. See `.env.example` for the required environment variables.

Use `wsgi:app` with a WSGI-compatible hosting platform, or run `python run.py` locally. The SQLite database is stored in `instance/ava.sqlite3`; use a managed database for multi-server deployments.
