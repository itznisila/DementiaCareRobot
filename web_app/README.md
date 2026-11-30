# CareCircle Flask web app

CareCircle is the caregiver-facing web app for the Dementia Care Robot. It currently provides:

- caregiver registration and sign-in
- a dashboard for today's routine and recent memories
- a memory rewinding page with a safe integration boundary for Component 3
- a daily routine and medication reminder page

## Run locally

From the repository root:

```powershell
pip install -r requirements.txt
python run_web_app.py
```

Open `http://127.0.0.1:5000`. The SQLite database is created at `web_app/caregiver.db` on first run.

## Connecting the robot

`web_app/robot_service.py` is the integration boundary. It lazily imports `component3_rewind/modules/llm.py`, so the UI works even when the audio/LLM dependencies are not installed. Replace `rewind_memory()` with the team's service call when Component 3 has a stable API. The same pattern can be used for robot status, emotion notifications, and outbound reminder delivery.

Before deployment, set a strong `SECRET_KEY`, move SQLite to a managed database, add CSRF protection, and run behind a production WSGI server.
