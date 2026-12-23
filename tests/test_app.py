from app.app import app

client = app.test_client()

def test_health():
    assert client.get("/health").status_code == 200

def test_data():
    data = client.get("/api/facilities").get_json()
    assert len(data["facilities"]) == 3
    assert data["facilities"][0]["name"] == "Coimbatore Solar Park"

def test_total():
    summary = client.get("/api/facilities").get_json()["summary"]
    assert summary["total_generation"] == 690
    assert summary["offline"] == 1

def test_failure_detected(monkeypatch):
    monkeypatch.setenv("SIMULATE_FAILURE", "true")
    assert client.get("/health").status_code == 503
