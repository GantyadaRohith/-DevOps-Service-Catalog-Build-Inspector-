import os
import time
import threading
import requests
from flask import Flask, jsonify, request, render_template_string

app = Flask(__name__)

# Configuration
CATALOG_URL = os.environ.get("CATALOG_URL", "http://localhost:8080")
SERVICE_ID = "svc-order-live"
SERVICE_NAME = "live-order-service"
ENVIRONMENT = "prod"
PORT = int(os.environ.get("PORT", 5001))
HOST = os.environ.get("SERVICE_HOST", "localhost")
OWNER_TEAM = "Order-Squad"

# Current state
service_state = {
    "status": "HEALTHY",
    "message": "Service operating nominally",
    "last_sync": None
}

mock_orders = [
    {"id": "ORD-1001", "item": "Cloud Server Pod", "amount": 120.00, "status": "COMPLETED"},
    {"id": "ORD-1002", "item": "Database Storage (500GB)", "amount": 45.00, "status": "PROCESSING"}
]

def sync_with_catalog(new_status, reason=""):
    """Sends status update to the DevOps Catalog."""
    service_state["status"] = new_status
    service_state["message"] = reason
    service_state["last_sync"] = time.strftime("%Y-%m-%d %H:%M:%S")

    payload = {
        "id": SERVICE_ID,
        "name": SERVICE_NAME,
        "environment": ENVIRONMENT,
        "status": new_status,
        "host": HOST,
        "port": PORT,
        "ownerTeam": OWNER_TEAM
    }

    try:
        url = f"{CATALOG_URL}/api/v1/services"
        res = requests.post(url, json=payload, timeout=3)
        if res.status_code in [200, 201]:
            print(f"[CATALOG SYNC] Updated catalog to {new_status}: {res.status_code}")
            return True, "Synced with DevOps Catalog"
        else:
            print(f"[CATALOG SYNC] Unexpected response: {res.status_code}")
            return False, f"Catalog returned HTTP {res.status_code}"
    except Exception as e:
        print(f"[CATALOG SYNC ERROR] Failed to reach catalog at {CATALOG_URL}: {e}")
        return False, f"Connection error: {str(e)}"

def startup_registration():
    """Tries to register with the catalog shortly after startup."""
    time.sleep(2)
    for attempt in range(5):
        success, _ = sync_with_catalog("HEALTHY", "Initial startup registration")
        if success:
            break
        time.sleep(3)

# HTML UI for Chaos Control Center
HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Chaos Control - {{ name }}</title>
    <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.3/dist/css/bootstrap.min.css" rel="stylesheet">
    <link href="https://cdn.jsdelivr.net/npm/bootstrap-icons@1.11.3/font/bootstrap-icons.min.css" rel="stylesheet">
    <style>
        body { background-color: #0f172a; color: #f8fafc; font-family: system-ui, -apple-system, sans-serif; }
        .card { background-color: #1e293b; border: 1px solid #334155; border-radius: 12px; }
        .badge-HEALTHY { background-color: #166534; color: #dcfce7; }
        .badge-DEGRADED { background-color: #854d0e; color: #fef9c3; }
        .badge-DOWN { background-color: #991b1b; color: #fee2e2; }
    </style>
</head>
<body class="py-5">
    <div class="container" style="max-width: 680px;">
        <div class="card p-4 shadow-lg mb-4">
            <div class="d-flex justify-content-between align-items-center mb-3">
                <div>
                    <h3 class="fw-bold mb-0">🐒 Chaos Monkey Controller</h3>
                    <small class="text-secondary">{{ name }} (Port {{ port }})</small>
                </div>
                <span class="badge badge-{{ status }} fs-6 px-3 py-2">
                    {{ status }}
                </span>
            </div>
            
            <p class="text-secondary">
                Use the buttons below to inject failures or recover this microservice. 
                Any status change here triggers an instant webhook to the 
                <a href="http://localhost:8080" target="_blank" class="text-info text-decoration-none">DevOps Catalog Dashboard</a>!
            </p>

            <div class="d-grid gap-3 mb-4">
                <button onclick="setChaos('healthy')" class="btn btn-success btn-lg d-flex align-items-center justify-content-center gap-2">
                    <i class="bi bi-check-circle-fill"></i>
                    🟢 Set HEALTHY (Normal Traffic)
                </button>
                <button onclick="setChaos('degrade')" class="btn btn-warning btn-lg d-flex align-items-center justify-content-center gap-2">
                    <i class="bi bi-exclamation-triangle-fill"></i>
                    🟡 Simulate DEGRADED (High Latency / Partial DB Fail)
                </button>
                <button onclick="setChaos('crash')" class="btn btn-danger btn-lg d-flex align-items-center justify-content-center gap-2">
                    <i class="bi bi-x-octagon-fill"></i>
                    🔴 Simulate CRASH / DOWN (Complete Service Outage)
                </button>
            </div>

            <div class="p-3 rounded bg-dark border border-secondary small">
                <div><strong>Current Message:</strong> <span id="syncMsg" class="text-light">{{ message }}</span></div>
                <div><strong>Last Sync:</strong> <span id="syncTime" class="text-secondary">{{ last_sync }}</span></div>
                <div class="mt-2">
                    <a href="http://localhost:8080" target="_blank" class="btn btn-outline-info btn-sm">
                        <i class="bi bi-speedometer2 me-1"></i> Open DevOps Catalog (Port 8080)
                    </a>
                </div>
            </div>
        </div>

        <div class="card p-4 shadow">
            <h5 class="fw-bold mb-3"><i class="bi bi-box-seam me-2 text-primary"></i>Mock Business Endpoints</h5>
            <ul class="list-group list-group-flush bg-transparent">
                <li class="list-group-item bg-transparent text-secondary d-flex justify-content-between">
                    <span><code>GET /health</code></span>
                    <span>Health Probe (returns 200 or 503)</span>
                </li>
                <li class="list-group-item bg-transparent text-secondary d-flex justify-content-between">
                    <span><code>GET /api/orders</code></span>
                    <span>List all orders</span>
                </li>
            </ul>
        </div>
    </div>

    <script>
        async function setChaos(type) {
            try {
                const res = await fetch('/api/chaos/' + type, { method: 'POST' });
                const data = await res.json();
                window.location.reload();
            } catch (e) {
                alert('Request failed');
            }
        }
    </script>
</body>
</html>
"""

@app.route("/")
def index():
    return render_template_string(
        HTML_TEMPLATE,
        name=SERVICE_NAME,
        port=PORT,
        status=service_state["status"],
        message=service_state["message"],
        last_sync=service_state["last_sync"] or "Not synced yet"
    )

@app.route("/health")
def health():
    if service_state["status"] == "DOWN":
        return jsonify({"status": "DOWN", "error": service_state["message"]}), 503
    elif service_state["status"] == "DEGRADED":
        return jsonify({"status": "DEGRADED", "warning": service_state["message"]}), 200
    return jsonify({"status": "UP", "message": "All dependencies healthy"}), 200

@app.route("/api/orders", methods=["GET"])
def get_orders():
    if service_state["status"] == "DOWN":
        return jsonify({"error": "Service unavailable"}), 503
    if service_state["status"] == "DEGRADED":
        time.sleep(1.5) # Simulate latency
    return jsonify(mock_orders), 200

@app.route("/api/chaos/healthy", methods=["POST"])
def chaos_healthy():
    ok, msg = sync_with_catalog("HEALTHY", "Recovered to healthy state")
    return jsonify({"status": "HEALTHY", "synced": ok, "message": msg})

@app.route("/api/chaos/degrade", methods=["POST"])
def chaos_degrade():
    ok, msg = sync_with_catalog("DEGRADED", "High load: 95% CPU, slow queries")
    return jsonify({"status": "DEGRADED", "synced": ok, "message": msg})

@app.route("/api/chaos/crash", methods=["POST"])
def chaos_crash():
    ok, msg = sync_with_catalog("DOWN", "Fatal error: Database connection severed")
    return jsonify({"status": "DOWN", "synced": ok, "message": msg})

if __name__ == "__main__":
    # Start auto-registration in background thread
    threading.Thread(target=startup_registration, daemon=True).start()
    app.run(host="0.0.0.0", port=PORT)
