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
<html lang="en" data-theme="light">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <meta name="color-scheme" content="light dark">
    <title>Chaos Control - {{ name }}</title>
    <script>
        // Same theme behaviour as the DevOps Catalog, applied before first paint.
        (function () {
            var saved = null;
            try { saved = localStorage.getItem('theme'); } catch (e) {}
            var prefersDark = window.matchMedia('(prefers-color-scheme: dark)').matches;
            document.documentElement.dataset.theme = saved || (prefersDark ? 'dark' : 'light');
        })();
    </script>
    <link rel="preconnect" href="https://fonts.googleapis.com">
    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
    <link href="https://fonts.googleapis.com/css2?family=Atkinson+Hyperlegible:wght@400;700&display=swap" rel="stylesheet">
    <style>
        :root {
            --font: "Atkinson Hyperlegible", "Segoe UI", system-ui, sans-serif;
            --code: ui-monospace, "Cascadia Mono", Consolas, monospace;
            --r-sm: 8px;
            --r-lg: 12px;
        }
        [data-theme="light"] {
            --bg: #f2f4f3; --surface: #ffffff; --raised: #f7f9f8;
            --ink: #1b2226; --muted: #5a666d; --line: #dbe1df;
            --brand: #0d6275; --brand-ink: #ffffff; --brand-soft: #e3f0f2;
            --ok: #2b8a3e; --warn: #a96500; --down: #c92f3b;
            --ok-soft: #e6f4e9; --warn-soft: #fbf0de; --down-soft: #fbe6e8;
        }
        [data-theme="dark"] {
            --bg: #191c1e; --surface: #212528; --raised: #272c30;
            --ink: #e8ecec; --muted: #9ba7ab; --line: #353b40;
            --brand: #62b9cb; --brand-ink: #10262b; --brand-soft: #1e353a;
            --ok: #5cc77a; --warn: #eea641; --down: #f2767d;
            --ok-soft: #1e3324; --warn-soft: #3a2d17; --down-soft: #3b2224;
        }

        *, *::before, *::after { box-sizing: border-box; }
        body { margin: 0; background: var(--bg); color: var(--ink); font: 400 16px/1.5 var(--font); -webkit-font-smoothing: antialiased; }
        h1, h2, h3, p { margin: 0; }
        a { color: var(--brand); }
        code { font-family: var(--code); font-size: 0.9em; }
        :is(button, a):focus-visible { outline: 3px solid var(--brand); outline-offset: 2px; }

        .shell { max-width: 760px; margin: 0 auto; padding: 0 20px 48px; }

        .topbar { display: flex; align-items: center; justify-content: space-between; gap: 16px; padding: 20px 0; flex-wrap: wrap; }
        .topbar h1 { font-size: 22px; font-weight: 700; letter-spacing: -0.01em; }
        .topbar p { color: var(--muted); font-size: 15px; }
        .topbar-actions { display: flex; gap: 8px; }

        .btn {
            display: inline-flex; align-items: center; justify-content: center; gap: 8px;
            min-height: 40px; padding: 0 16px; white-space: nowrap;
            font: 700 15px/1 var(--font); color: var(--ink); text-decoration: none;
            background: var(--surface); border: 1px solid var(--line); border-radius: var(--r-sm); cursor: pointer;
        }
        .btn:hover { background: var(--raised); }
        .btn-icon { width: 40px; padding: 0; }
        .btn svg { width: 18px; height: 18px; }
        [data-theme="light"] .icon-sun, [data-theme="dark"] .icon-moon { display: none; }

        .panel { background: var(--surface); border: 1px solid var(--line); border-radius: var(--r-lg); padding: 22px 24px; margin-bottom: 20px; }
        .panel h2 { font-size: 18px; font-weight: 700; }
        .panel > p.lead { color: var(--muted); font-size: 15px; margin-top: 2px; }

        .dot { width: 12px; height: 12px; border-radius: 50%; display: inline-block; flex: none; background: var(--muted); }
        .dot.HEALTHY { background: var(--ok); }
        .dot.DEGRADED { background: var(--warn); }
        .dot.DOWN { background: var(--down); }

        /* Current state */
        .now { display: grid; grid-template-columns: auto 1fr; gap: 4px 16px; align-items: center; }
        .now .label { grid-column: 1 / -1; color: var(--muted); font-size: 14px; }
        .now .big { font-size: 30px; font-weight: 700; line-height: 1.15; display: flex; align-items: center; gap: 12px; grid-column: 1 / -1; }
        .now .big .dot { width: 16px; height: 16px; }
        .facts { margin: 16px 0 0; display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 0 24px; }
        .facts div { padding: 10px 0; border-top: 1px solid var(--line); min-width: 0; }
        .facts dt { font-size: 14px; color: var(--muted); }
        .facts dd { margin: 2px 0 0; font-weight: 700; overflow-wrap: anywhere; }
        .sync { margin-top: 14px; padding: 10px 14px; border-radius: var(--r-sm); font-size: 15px; background: var(--raised); }
        .sync[data-ok="true"] { background: var(--ok-soft); }
        .sync[data-ok="false"] { background: var(--down-soft); }
        .sync:empty { display: none; }

        /* Options */
        .options { display: grid; gap: 10px; margin-top: 16px; }
        .option {
            display: grid; grid-template-columns: auto 1fr auto; gap: 2px 14px; align-items: center;
            width: 100%; padding: 14px 16px; text-align: left;
            font: inherit; color: inherit; background: var(--surface);
            border: 1px solid var(--line); border-radius: var(--r-sm); cursor: pointer;
        }
        .option:hover { background: var(--raised); }
        .option:disabled { cursor: progress; opacity: 0.6; }
        .option .dot { grid-row: 1 / span 2; }
        .option strong { font-size: 17px; }
        .option span.what { grid-column: 2; color: var(--muted); font-size: 15px; }
        .option .tag { grid-row: 1 / span 2; grid-column: 3; font-size: 13px; font-weight: 700; padding: 3px 10px; border-radius: 6px; visibility: hidden; }
        .option[aria-checked="true"] .tag { visibility: visible; }
        .option[aria-checked="true"].HEALTHY { background: var(--ok-soft); border-color: var(--ok); }
        .option[aria-checked="true"].DEGRADED { background: var(--warn-soft); border-color: var(--warn); }
        .option[aria-checked="true"].DOWN { background: var(--down-soft); border-color: var(--down); }
        .option.HEALTHY .tag { color: var(--ok); }
        .option.DEGRADED .tag { color: var(--warn); }
        .option.DOWN .tag { color: var(--down); }

        /* Endpoints */
        .endpoints { list-style: none; margin: 14px 0 0; padding: 0; }
        .endpoints li { display: grid; grid-template-columns: minmax(0, 1fr) auto; gap: 2px 16px; align-items: center; padding: 12px 0; border-top: 1px solid var(--line); }
        .endpoints li:first-child { border-top: 0; }
        .endpoints .expect { grid-column: 1; color: var(--muted); font-size: 15px; }
        .endpoints a.btn { grid-row: 1 / span 2; grid-column: 2; min-height: 34px; font-size: 14px; }

        footer { color: var(--muted); font-size: 14px; }

        @media (max-width: 560px) {
            .facts { grid-template-columns: 1fr; }
            .topbar-actions { width: 100%; }
            .topbar-actions .btn:last-child { margin-left: auto; }
        }
    </style>
</head>
<body data-status="{{ status }}">
<div class="shell">

    <header class="topbar">
        <div>
            <h1>Chaos Monkey Controller</h1>
            <p>{{ name }} on port {{ port }}</p>
        </div>
        <div class="topbar-actions">
            <button class="btn btn-icon" id="themeButton" type="button" aria-label="Switch to dark theme">
                <svg class="icon-moon" viewBox="0 0 20 20" fill="none" stroke="currentColor" stroke-width="1.7" aria-hidden="true"><path d="M16.5 12.2A7 7 0 0 1 7.8 3.5a7 7 0 1 0 8.7 8.7z"/></svg>
                <svg class="icon-sun" viewBox="0 0 20 20" fill="none" stroke="currentColor" stroke-width="1.7" aria-hidden="true"><circle cx="10" cy="10" r="3.6"/><path d="M10 1.8v2.1M10 16.1v2.1M1.8 10h2.1M16.1 10h2.1M4.2 4.2l1.5 1.5M14.3 14.3l1.5 1.5M4.2 15.8l1.5-1.5M14.3 5.7l1.5-1.5"/></svg>
            </button>
            <a class="btn" href="http://localhost:8080" target="_blank" rel="noopener">Open DevOps Catalog</a>
        </div>
    </header>

    <section class="panel" aria-labelledby="nowLabel">
        <div class="now">
            <p class="label" id="nowLabel">This service is currently</p>
            <p class="big"><span class="dot" id="nowDot"></span><span id="nowStatus">{{ status }}</span></p>
        </div>
        <dl class="facts">
            <div><dt>Reason</dt><dd id="syncMsg">{{ message }}</dd></div>
            <div><dt>Last changed</dt><dd id="syncTime">{{ last_sync }}</dd></div>
        </dl>
        <p class="sync" id="syncResult" role="status"></p>
    </section>

    <section class="panel" aria-labelledby="optionsTitle">
        <h2 id="optionsTitle">Break or fix this service</h2>
        <p class="lead">Pick a state. It is sent to the DevOps Catalog straight away, and the DevOps Catalog Dashboard shows it within 15 seconds.</p>
        <div class="options" role="radiogroup" aria-labelledby="optionsTitle">
            <button class="option HEALTHY" type="button" role="radio" data-action="healthy" data-status="HEALTHY">
                <span class="dot HEALTHY"></span>
                <strong>Healthy</strong>
                <span class="tag">Current</span>
                <span class="what">Normal traffic. Health check and orders answer right away.</span>
            </button>
            <button class="option DEGRADED" type="button" role="radio" data-action="degrade" data-status="DEGRADED">
                <span class="dot DEGRADED"></span>
                <strong>Degraded</strong>
                <span class="tag">Current</span>
                <span class="what">Simulates high load and slow queries. Orders take about 1.5 seconds.</span>
            </button>
            <button class="option DOWN" type="button" role="radio" data-action="crash" data-status="DOWN">
                <span class="dot DOWN"></span>
                <strong>Down</strong>
                <span class="tag">Current</span>
                <span class="what">Simulates a lost database connection. Health check and orders fail.</span>
            </button>
        </div>
    </section>

    <section class="panel" aria-labelledby="endpointsTitle">
        <h2 id="endpointsTitle">Check what callers see</h2>
        <p class="lead">Open these to see how the service answers in its current state.</p>
        <ul class="endpoints">
            <li>
                <code>GET /health</code>
                <span class="expect" id="expectHealth"></span>
                <a class="btn" href="/health" target="_blank" rel="noopener">Open</a>
            </li>
            <li>
                <code>GET /api/orders</code>
                <span class="expect" id="expectOrders"></span>
                <a class="btn" href="/api/orders" target="_blank" rel="noopener">Open</a>
            </li>
        </ul>
    </section>

    <footer>For testing only. These controls change a simulated service, not real infrastructure.</footer>
</div>

<script>
    const $ = (id) => document.getElementById(id);
    const NAMES = { HEALTHY: 'Healthy', DEGRADED: 'Degraded', DOWN: 'Down' };
    // What each endpoint returns in each state, as implemented in app.py.
    const EXPECT = {
        HEALTHY: { health: 'Returns 200 with status UP.', orders: 'Returns the order list right away.' },
        DEGRADED: { health: 'Returns 200 with status DEGRADED and a warning.', orders: 'Returns the order list after about 1.5 seconds.' },
        DOWN: { health: 'Returns 503 with status DOWN.', orders: 'Returns 503, service unavailable.' }
    };
    // Reasons the server records for each action, as set in app.py.
    const REASONS = { HEALTHY: 'Recovered to healthy state', DEGRADED: 'High load: 95% CPU, slow queries', DOWN: 'Fatal error: Database connection severed' };
    let busy = false;

    function render(status) {
        document.body.dataset.status = status;
        $('nowDot').className = 'dot ' + status;
        $('nowStatus').textContent = NAMES[status] || status;
        document.querySelectorAll('.option').forEach((opt) => {
            opt.setAttribute('aria-checked', String(opt.dataset.status === status));
        });
        const expect = EXPECT[status] || { health: '', orders: '' };
        $('expectHealth').textContent = expect.health;
        $('expectOrders').textContent = expect.orders;
    }

    function stamp() {
        const d = new Date(), p = (n) => String(n).padStart(2, '0');
        return d.getFullYear() + '-' + p(d.getMonth() + 1) + '-' + p(d.getDate()) + ' ' + p(d.getHours()) + ':' + p(d.getMinutes()) + ':' + p(d.getSeconds());
    }

    async function setChaos(button) {
        if (busy || button.getAttribute('aria-checked') === 'true') return;
        busy = true;
        document.querySelectorAll('.option').forEach((opt) => { opt.disabled = true; });
        const result = $('syncResult');
        result.removeAttribute('data-ok');
        result.textContent = 'Sending to the catalog';
        try {
            const res = await fetch('/api/chaos/' + button.dataset.action, { method: 'POST' });
            if (!res.ok) throw new Error('this service answered ' + res.status);
            const data = await res.json();
            render(data.status);
            $('syncTime').textContent = stamp();
            $('syncMsg').textContent = REASONS[data.status] || '';
            result.dataset.ok = String(!!data.synced);
            result.textContent = data.synced
                ? 'Sent. The catalog now lists this service as ' + (NAMES[data.status] || data.status).toLowerCase() + '.'
                : 'Changed here, but the catalog did not get it. ' + (String(data.message).startsWith('Connection error')
                    ? 'The catalog could not be reached. Start it on port 8080, then pick the state again.'
                    : data.message + '.');
            result.title = data.synced ? '' : String(data.message);
        } catch (e) {
            result.dataset.ok = 'false';
            result.textContent = 'Nothing changed: ' + e.message + '.';
        } finally {
            busy = false;
            document.querySelectorAll('.option').forEach((opt) => { opt.disabled = false; });
        }
    }

    document.querySelectorAll('.option').forEach((opt) => opt.addEventListener('click', () => setChaos(opt)));

    function syncThemeButton() {
        const dark = document.documentElement.dataset.theme === 'dark';
        $('themeButton').setAttribute('aria-label', dark ? 'Switch to light theme' : 'Switch to dark theme');
    }
    $('themeButton').addEventListener('click', () => {
        const next = document.documentElement.dataset.theme === 'dark' ? 'light' : 'dark';
        document.documentElement.dataset.theme = next;
        try { localStorage.setItem('theme', next); } catch (e) {}
        syncThemeButton();
    });

    syncThemeButton();
    render(document.body.dataset.status);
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
