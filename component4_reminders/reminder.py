import base64
import os
import tempfile
from datetime import datetime, timedelta

os.environ.update(REMINDER_DB=os.path.join(tempfile.mkdtemp(), "t.db"), SPEAKER="console",
                  SCHEDULER="off", CAREGIVER_PASSWORD="secret")

from fastapi.testclient import TestClient  # noqa: E402
from app import engine  # noqa: E402
from app.database import db  # noqa: E402
from app.main import app  # noqa: E402

AUTH = {"Authorization": "Basic " + base64.b64encode(b"caregiver:secret").decode()}
client = TestClient(app, headers=AUTH)


def make(kind="medication", at="09:00", **kw):
    body = {"kind": kind, "title": "Morning tablet", "time": at, **kw}
    r = client.post("/api/reminders", json=body)
    assert r.status_code == 201, r.text
    return r.json()["id"]


def reset():
    with db() as c:
        for t in ("reminders", "events", "alerts"):
            c.execute(f"DELETE FROM {t}")


def at(h, m):
    return datetime.now().replace(hour=h, minute=m, second=0, microsecond=0)


def test_auth_required():
    assert TestClient(app).get("/api/reminders").status_code == 401


def test_validation():
    assert client.post("/api/reminders", json={"kind": "meal", "title": "x", "time": "25:99"}).status_code == 422
    assert client.post("/api/reminders", json={"kind": "meal", "title": "x", "time": "08:00", "days": []}).status_code == 422


def test_fires_on_time_and_default_text():
    reset(); make(medicine_name="Metformin", dose="1 tablet")
    said = []
    engine.tick(at(8, 59), speak=lambda t, l: said.append(t)); assert said == []
    engine.tick(at(9, 0), speak=lambda t, l: said.append(t))
    assert said == ["It is time to take your Metformin. 1 tablet"]


def test_repeat_then_alert_caregiver_when_missed():
    reset(); make(); said = []
    sp = lambda t, l: said.append(t)
    for minutes in (0, 5, 10):
        engine.tick(at(9, minutes), speak=sp)
    assert len(said) == 3
    engine.tick(at(9, 15), speak=sp)  # still no answer
    with db() as c:
        assert c.execute("SELECT status FROM events").fetchone()[0] == "missed"
        assert c.execute("SELECT COUNT(*) FROM alerts").fetchone()[0] == 1


def test_acknowledged_stops_repeats_and_no_alert():
    reset(); make(); said = []
    sp = lambda t, l: said.append(t)
    engine.tick(at(9, 0), speak=sp)
    with db() as c:
        eid = c.execute("SELECT id FROM events").fetchone()[0]
    assert engine.acknowledge(eid)
    for m in (5, 10, 15):
        engine.tick(at(9, m), speak=sp)
    assert len(said) == 1
    with db() as c:
        assert c.execute("SELECT COUNT(*) FROM alerts").fetchone()[0] == 0


def test_only_fires_on_chosen_days():
    reset(); today = datetime.now().weekday(); other = (today + 1) % 7
    make(days=[other]); said = []
    engine.tick(at(9, 0), speak=lambda t, l: said.append(t))
    assert said == []

#test
def test_meal_missed_has_no_alert_and_does_not_fire_twice_a_day():
    reset(); make(kind="meal", at="13:00"); said = []
    sp = lambda t, l: said.append(t)
    for m in (0, 5, 10, 15, 16, 17):
        engine.tick(at(13, m), speak=sp)
    assert len(said) == 3
    with db() as c:
        assert c.execute("SELECT COUNT(*) FROM alerts").fetchone()[0] == 0
