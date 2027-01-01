# Local AI-Powered CRUD API

A FastAPI backend and browser workspace for managing notes and asking a locally hosted Llama model through Ollama. SQLite stores notes and question history across restarts. No paid API key is required.

## Open the application

After starting the server, open [Workspace](http://127.0.0.1:8000/), [Swagger documentation](http://127.0.0.1:8000/docs), or [health check](http://127.0.0.1:8000/health). These addresses work on the computer running the server. A public hosted URL is not included.

## Linux / Ubuntu (including WSL with systemd)

Install Python and the local model on the same Linux environment as the API.

```bash
sudo apt update
sudo apt install -y python3 python3-venv python3-pip curl git
ps -p 1 -o comm=
```

The last command should print `systemd` for the service section. For WSL, enable it in `/etc/wsl.conf` with `[boot]` and `systemd=true`, then run `wsl --shutdown` in Windows PowerShell and reopen Ubuntu. Install WSL first if Ubuntu is not installed.

Install Ollama using its official installer, then download and verify the model. The model download requires disk space and internet access.

```bash
curl -fsSL https://ollama.com/install.sh | sh
sudo systemctl enable --now ollama
ollama pull llama3.2:1b
ollama list
curl http://127.0.0.1:11434/api/generate -d '{"model":"llama3.2:1b","prompt":"What is an API?","stream":false}'
```

From the cloned or extracted project folder run

```bash
python3 -m venv venv
source venv/bin/activate
python -m pip install -r requirements-dev.txt
python -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```

Open the links above. Stop the foreground server with Ctrl+C before installing the service.

## Windows development

Install Python 3.11 or newer and Ollama for Windows. Start Ollama and run `ollama pull llama3.2:1b`. In PowerShell, from the project folder run

```powershell
py -m venv venv
.\venv\Scripts\python.exe -m pip install -r requirements-dev.txt
.\venv\Scripts\python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```

Use Linux or WSL for the systemd requirement. Windows does not run systemd units.

## API endpoints

| Method | Path | Result |
| --- | --- | --- |
| GET | /health | API health |
| POST | /notes | Create a note, 201 |
| GET | /notes | List notes |
| GET | /notes/{note_id} | Read one note, 404 if missing |
| PUT | /notes/{note_id} | Replace title and content, 404 if missing |
| DELETE | /notes/{note_id} | Delete a note, 204 or 404 |
| POST | /ai/ask | Ask Ollama and save the answer |
| GET | /ai/history | List saved questions and answers |

Example request bodies

```json
{"title":"Study notes","content":"Review REST endpoints"}
```

```json
{"question":"What is a REST API?"}
```

The AI endpoint returns 503 if Ollama is unavailable or cannot provide an answer. Failed requests are not saved.

## Configuration

| Variable | Default |
| --- | --- |
| OLLAMA_MODEL | llama3.2:1b |
| OLLAMA_URL | http://127.0.0.1:11434 |
| DATABASE_URL | sqlite:///./app.db |

The database is created in the working directory. Set the environment variables before starting the app. The service file sets the model explicitly. The small default model is suitable for a laptop and can be changed to another installed Ollama model.

## Run as a Linux service

With the Linux virtual environment installed and the foreground server stopped, run as your normal user

```bash
bash install-service.sh
systemctl is-enabled local-ai-api
systemctl status local-ai-api --no-pager
```

The installer fills in the current user and project directory, installs the unit using sudo, reloads systemd and enables the service. The project path must contain only letters, digits, slash, underscore, period or hyphen. Review `local-ai-api.service` before installing. The service listens on loopback only.

```bash
sudo systemctl restart local-ai-api
journalctl -u local-ai-api -n 30 --no-pager
```

To verify automatic restart, record the Main PID from status, then run the following on your own test service

```bash
sudo systemctl kill -s SIGKILL local-ai-api
sleep 5
systemctl status local-ai-api --no-pager
journalctl -u local-ai-api -n 30 --no-pager
```

Check that the service is active with a new PID. Saved data remains in app.db. To remove the service, use `sudo systemctl disable --now local-ai-api` and remove the installed unit from `/etc/systemd/system/`, then run `sudo systemctl daemon-reload`.

## Tests

```bash
python -m pytest -q
```

Tests use a temporary SQLite database and mock the model call. Real model integration requires Ollama and the downloaded model.

## Screenshots

The included images show the running workspace and a successful Swagger CRUD request. See [screenshots/README.md](screenshots/README.md) for the remaining Linux and Ollama evidence required by the student guide.

## Troubleshooting

- Connection refused on 11434: check `systemctl status ollama` and restart it if needed.
- Model not found: run `ollama list` and set OLLAMA_MODEL to the exact installed name.
- Port 8000 already in use: stop the foreground server or existing service before starting another.
- Service fails: check the installed virtual environment path and `journalctl -u local-ai-api`.
- Code changes are not visible in the service until you restart it.

This project is intended for local learning. It has no authentication. Add authentication, rate limiting and TLS before exposing it to other users.
