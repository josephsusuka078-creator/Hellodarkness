from flask import Flask, jsonify
from flask_cors import CORS
import threading
import time
import requests
import hashlib
import os
from datetime import datetime

app = Flask(__name__)
CORS(app)

# =========================
# STATE
# =========================

running = False

stats = {
    "requests": 0,
    "changes": 0,
    "alerts": 0,
    "errors": 0,
    "logs": []
}

TARGET = "https://www.dashmetry.com"
last_hash = None

# =========================
# LOGGING
# =========================

def log(msg):
    ts = datetime.now().strftime("%H:%M:%S")
    line = f"[{ts}] {msg}"
    print(line)
    stats["logs"].append(line)
    stats["logs"] = stats["logs"][-150:]

# =========================
# HASH
# =========================

def hash_html(html):
    return hashlib.sha256(html.encode(errors="ignore")).hexdigest()

# =========================
# MONITOR LOOP
# =========================

def monitor():
    global running, last_hash

    while True:
        if not running:
            time.sleep(1)
            continue

        try:
            stats["requests"] += 1

            r = requests.get(TARGET, timeout=10)
            html = r.text

            h = hash_html(html)

            if last_hash and last_hash != h:
                stats["changes"] += 1
                stats["alerts"] += 1
                log("CONTENT CHANGE DETECTED")

            last_hash = h

            if "<script" in html.lower():
                stats["alerts"] += 1
                log("POTENTIAL SCRIPT DETECTED")

            log(f"Checked {TARGET} | {r.status_code}")

        except Exception as e:
            stats["errors"] += 1
            log(f"ERROR: {e}")

        time.sleep(10)

# =========================
# API ROUTES
# =========================

@app.route("/api/stats")
def get_stats():
    return jsonify(stats)

@app.route("/api/start")
def start():
    global running
    running = True
    log("MONITOR STARTED")
    return {"status": "started"}

@app.route("/api/stop")
def stop():
    global running
    running = False
    log("MONITOR STOPPED")
    return {"status": "stopped"}

# =========================
# START MONITOR THREAD
# =========================

threading.Thread(target=monitor, daemon=True).start()

# =========================
# RENDER ENTRY POINT
# =========================

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 10000))
    app.run(host="0.0.0.0", port=port)