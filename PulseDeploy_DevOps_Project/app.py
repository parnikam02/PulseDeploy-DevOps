import json
import os
import threading
from datetime import datetime, timezone
from pathlib import Path
from flask import Flask, jsonify, render_template, request

app = Flask(__name__)
DATA_FILE = Path(os.getenv("DATA_FILE", "data/state.json"))
lock = threading.Lock()

DEFAULT_STATE = {
    "service": {"status": "healthy", "version": "v1.0.0", "strategy": "blue-green",
                "auto_heal": True, "checks": 0, "failures": 0, "recoveries": 0},
    "deployments": [{"version": "v1.0.0", "status": "healthy", "strategy": "initial",
                     "created_at": "Initial release", "note": "Starting version"}],
    "events": [{"time": "Initial setup", "kind": "success", "message": "PulseDeploy initialized; service is healthy."}],
    "next_version": 1
}

def now():
    return datetime.now(timezone.utc).astimezone().strftime("%Y-%m-%d %H:%M:%S")

def load_state():
    DATA_FILE.parent.mkdir(parents=True, exist_ok=True)
    if not DATA_FILE.exists():
        save_state(DEFAULT_STATE.copy())
    try:
        return json.loads(DATA_FILE.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError):
        return json.loads(json.dumps(DEFAULT_STATE))

def save_state(state):
    DATA_FILE.parent.mkdir(parents=True, exist_ok=True)
    DATA_FILE.write_text(json.dumps(state, indent=2), encoding="utf-8")

def event(state, kind, message):
    state["events"].insert(0, {"time": now(), "kind": kind, "message": message})
    state["events"] = state["events"][:30]

@app.get("/")
def dashboard():
    return render_template("index.html")

@app.get("/api/state")
def api_state():
    with lock:
        return jsonify(load_state())

@app.post("/api/deploy")
def deploy():
    data = request.get_json(silent=True) or {}
    strategy = data.get("strategy", "blue-green")
    note = str(data.get("note", "Manual release")).strip()[:100]
    if strategy not in ("blue-green", "rolling"):
        return jsonify(error="Choose blue-green or rolling deployment."), 400
    with lock:
        state = load_state()
        current = state["service"]["version"]
        number = state["next_version"] + 1
        version = f"v1.{number}.0"
        state["next_version"] = number
        # A deployment is healthy unless a failure is deliberately injected afterwards.
        state["service"].update(status="healthy", version=version, strategy=strategy)
        state["deployments"].insert(0, {"version": version, "status": "healthy",
            "strategy": strategy, "created_at": now(), "note": note, "replaced": current})
        state["deployments"] = state["deployments"][:12]
        event(state, "success", f"{strategy.title()} deployment completed: {version} (replaced {current}).")
        save_state(state)
        return jsonify(message="Deployment completed", state=state), 201

@app.post("/api/failure")
def inject_failure():
    with lock:
        state = load_state()
        state["service"]["status"] = "unhealthy"
        state["service"]["failures"] += 1
        event(state, "danger", "Failure injected: application health check is now failing.")
        save_state(state)
        return jsonify(message="Failure injected", state=state)

@app.post("/api/health-check")
def health_check():
    with lock:
        state = load_state()
        service = state["service"]
        service["checks"] += 1
        if service["status"] == "healthy":
            event(state, "success", f"Health check #{service['checks']}: service is healthy.")
            message = "Health check passed."
            status_code = 200
        elif service["auto_heal"]:
            healthy = next((d for d in state["deployments"] if d["status"] == "healthy"
                            and d["version"] != service["version"]), None)
            if healthy:
                failed_version = service["version"]
                service.update(status="healthy", version=healthy["version"])
                service["recoveries"] += 1
                event(state, "warning", f"Self-healing rollback: {failed_version} was replaced with {healthy['version']}.")
                message = f"Failure detected. Automatically rolled back to {healthy['version']}."
            else:
                service["status"] = "healthy"
                service["recoveries"] += 1
                event(state, "warning", "Self-healing restart simulation restored the service.")
                message = "Failure detected. Simulated automatic restart restored the service."
            status_code = 200
        else:
            event(state, "danger", f"Health check #{service['checks']}: service remains unhealthy; auto-heal is disabled.")
            message = "Service is unhealthy. Enable auto-healing to recover."
            status_code = 503
        save_state(state)
        return jsonify(message=message, state=state), status_code

@app.post("/api/auto-heal")
def toggle_auto_heal():
    data = request.get_json(silent=True) or {}
    enabled = bool(data.get("enabled", True))
    with lock:
        state = load_state()
        state["service"]["auto_heal"] = enabled
        event(state, "info", f"Automatic recovery {'enabled' if enabled else 'disabled'}.")
        save_state(state)
        return jsonify(state=state)

@app.post("/api/rollback")
def rollback():
    with lock:
        state = load_state()
        current = state["service"]["version"]
        previous = next((d for d in state["deployments"] if d["version"] != current and d["status"] == "healthy"), None)
        if not previous:
            return jsonify(error="No previous healthy release is available."), 409
        state["service"].update(version=previous["version"], status="healthy")
        event(state, "warning", f"Manual rollback completed: {current} → {previous['version']}.")
        save_state(state)
        return jsonify(message=f"Rolled back to {previous['version']}.", state=state)

@app.get("/health")
def health():
    state = load_state()
    healthy = state["service"]["status"] == "healthy"
    return jsonify(status="healthy" if healthy else "unhealthy"), 200 if healthy else 503

@app.get("/api/metrics")
def metrics():
    s = load_state()["service"]
    return jsonify({"health_checks": s["checks"], "failures": s["failures"],
                    "recoveries": s["recoveries"], "uptime_score": round(
                        100 * (s["checks"] - min(s["failures"], s["checks"])) / max(s["checks"], 1), 1)})

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.getenv("PORT", "5000")))
