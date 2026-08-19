# Python AI Voice Assistant

```text
ai-voice-assistant/
|
|-- app/
|   |-- __init__.py
|   |-- main.py                  # FastAPI application and health endpoint
|   |-- config.py                # Environment-based settings
|   |-- api/
|   |   |-- __init__.py
|   |   |-- routes.py             # Voice assistant API routes
|   |   |-- websocket.py          # Real-time voice session endpoint
|   |   |-- schemas.py            # Request and response models
|   |-- services/
|       |-- __init__.py
|       |-- session.py             # Request/session orchestration
|       |-- health.py              # Dependency health checks
|   |
|   |-- audio/
|   |   |-- __init__.py
|   |   |-- recorder.py           # Microphone input
|   |   |-- player.py             # Spoken audio output
|   |
|   |-- speech/
|   |   |-- __init__.py
|   |   |-- transcriber.py        # Speech-to-text
|   |   |-- synthesizer.py        # Text-to-speech
|   |
|   |-- assistant/
|   |   |-- __init__.py
|   |   |-- brain.py              # AI model communication
|   |   |-- prompts.py             # System prompts
|   |   |-- memory.py              # Conversation memory
|   |
|   |-- tools/
|       |-- __init__.py
|       |-- calculator.py
|       |-- web_search.py
|       |-- system_commands.py
|
|-- tests/
|   |-- __init__.py
|   |-- test_api.py
|   |-- test_audio.py
|   |-- test_speech.py
|   |-- test_assistant.py
|   |-- test_health.py
|
|-- web/                          # Optional browser client
|   |-- index.html
|   |-- styles.css
|   |-- app.js
|
|-- deploy/
|   |-- nginx.conf                # Reverse proxy and WebSocket forwarding
|   |-- app.service               # Optional Linux systemd service
|   |-- healthcheck.py            # Container health check
|
|-- .github/
|   |-- workflows/
|       |-- ci.yml                # Tests, linting, and build checks
|       |-- deploy.yml            # Production deployment workflow
|
|-- .env                         # API keys; never commit this file
|-- .env.example                 # Required environment variable names
|-- .gitignore
|-- pyproject.toml                # Dependencies, tooling, and project metadata
|-- requirements.txt              # Production dependency lock/export
|-- Dockerfile                    # Production image
|-- docker-compose.yml            # Local production-like stack
|-- .dockerignore
|-- README.md                     # Setup and usage instructions
|-- run.py                        # Optional convenience launcher
```

## Deployment shape

```text
Browser or mobile client
		  |
		  | HTTPS / WebSocket
		  v
Reverse proxy (optional nginx)
		  |
		  v
FastAPI application container
		  |
		  +--> AI model provider
		  +--> Speech-to-text provider
		  +--> Text-to-speech provider
		  +--> Database or session store
```

## Production requirements

- Use `0.0.0.0` and the platform-provided `PORT` for the web server.
- Keep provider keys in deployment environment variables, never in source code.
- Expose `/health` for platform health checks.
- Configure CORS for the deployed client domain only.
- Use HTTPS because browsers require a secure context for microphone access.
- Store persistent conversation data outside the container.
- Add authentication, rate limiting, logging, and request timeouts before public release.
- Deploy the `Dockerfile` to a container platform such as Render, Railway, Fly.io, Azure, or AWS.

## Recommended build order

1. `audio/recorder.py`
2. `speech/transcriber.py`
3. `assistant/brain.py`
4. `speech/synthesizer.py`
5. `assistant/memory.py`
6. `tools/`
7. `api/` and `services/`
8. `main.py` and `/health`
9. `tests/`
10. `Dockerfile` and local `docker-compose.yml`
11. CI workflow and cloud deployment settings