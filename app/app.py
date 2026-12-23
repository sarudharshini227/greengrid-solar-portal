import json, logging, os, time, uuid
from pathlib import Path
from flask import Flask, g, jsonify, render_template, request

BASE = Path(__file__).parent
(BASE / "logs").mkdir(exist_ok=True)
logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s",
    handlers=[logging.StreamHandler(), logging.FileHandler(BASE / "logs" / "app.log")])
log = logging.getLogger("greengrid")

app = Flask(__name__)
stats = {"requests": 0, "errors": 0, "total_ms": 0.0}

def load_facilities():
    return json.loads((BASE / "data" / "facilities.json").read_text())

def summary(items):
    return {"total_facilities": len(items),
            "total_generation": sum(i["generation"] for i in items),
            "offline": sum(i["status"] == "Offline" for i in items)}

def healthy():
    return os.getenv("SIMULATE_FAILURE", "false").lower() != "true"

def version():
    return os.getenv("APP_VERSION", "1.0.0")

@app.before_request
def start():
    g.start, g.rid = time.time(), str(uuid.uuid4())[:8]

@app.after_request
def finish(response):
    ms = (time.time() - g.start) * 1000
    stats["requests"] += 1
    stats["total_ms"] += ms
    if response.status_code >= 500:
        stats["errors"] += 1
        log.error("id=%s path=%s status=%s", g.rid, request.path, response.status_code)
    else:
        log.info("id=%s path=%s status=%s ms=%.1f", g.rid, request.path, response.status_code, ms)
    response.headers["X-Request-ID"] = g.rid
    return response

@app.route("/")
def home():
    items = load_facilities()
    return render_template("index.html", facilities=items, summary=summary(items),
                           version=version(), healthy=healthy())

@app.route("/health")
def health():
    ok = healthy()
    return jsonify(status="healthy" if ok else "unhealthy", version=version()), 200 if ok else 503

@app.route("/api/facilities")
def facilities():
    items = load_facilities()
    return jsonify(facilities=items, summary=summary(items))

@app.route("/metrics")
def metrics():
    avg = stats["total_ms"] / stats["requests"] if stats["requests"] else 0
    return jsonify(requests=stats["requests"], errors=stats["errors"], avg_response_ms=round(avg, 2))

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
