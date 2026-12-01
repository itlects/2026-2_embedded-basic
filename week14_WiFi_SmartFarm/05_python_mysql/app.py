import os
import secrets
from contextlib import closing
from flask import Flask, request, render_template, redirect, url_for, abort, jsonify
import mysql.connector

app = Flask(__name__)
DEVICE_TOKEN = os.environ["FARM_DEVICE_TOKEN"]
if len(DEVICE_TOKEN) < 16:
    raise RuntimeError("FARM_DEVICE_TOKEN must have at least 16 characters")

def connect():
    return mysql.connector.connect(host="127.0.0.1", port=3306,
        user=os.environ.get("FARM_DB_USER", "farm14"),
        password=os.environ["FARM_DB_PASSWORD"], database="smartfarm14",
        connection_timeout=3)

def local_browser():
    # Web controls stay on the PC running this service.
    if request.remote_addr not in ("127.0.0.1", "::1"):
        abort(403)

@app.get("/")
def index():
    local_browser()
    with closing(connect()) as db, closing(db.cursor(dictionary=True)) as cur:
        cur.execute("SELECT led_desired, melody_seq FROM control_state WHERE id=1")
        state = cur.fetchone()
        cur.execute("SELECT * FROM measurements ORDER BY id DESC LIMIT 20")
        rows = cur.fetchall()
    return render_template("index.html", state=state, rows=rows)

@app.post("/control")
def control():
    local_browser()
    # Require same-origin browser POST; reject cross-origin forms.
    if request.headers.get("Origin") not in ("http://127.0.0.1:5000", "http://localhost:5000"):
        abort(403)
    action = request.form.get("action")
    with closing(connect()) as db, closing(db.cursor()) as cur:
        if action in ("on", "off"):
            cur.execute("UPDATE control_state SET led_desired=%s WHERE id=1", (action=="on",))
        elif action == "melody":
            cur.execute("UPDATE control_state SET melody_seq=melody_seq+1 WHERE id=1")
        else:
            abort(400)
        db.commit()
    return redirect(url_for("index"))

@app.post("/api/exchange")
def exchange():
    if not secrets.compare_digest(request.headers.get("X-Device-Token", ""), DEVICE_TOKEN):
        abort(401)
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        abort(400)
    try:
        temp = float(data["temperature"]); hum = float(data["humidity"])
        led = data["led_actual"]; ack = data["melody_ack"]
        if not (-40 <= temp <= 80 and 0 <= hum <= 100 and type(led) is bool
                and type(ack) is int and 0 <= ack <= 2**53-1):
            raise ValueError()
    except (KeyError, TypeError, ValueError, OverflowError):
        abort(400)
    with closing(connect()) as db, closing(db.cursor(dictionary=True)) as cur:
        cur.execute(
            "INSERT INTO measurements (temperature_c,humidity_pct,led_actual,melody_ack) VALUES (%s,%s,%s,%s)",
            (temp,hum,led,ack))
        cur.execute("SELECT led_desired, melody_seq FROM control_state WHERE id=1")
        state = cur.fetchone()
        db.commit()
    return jsonify(led=bool(state["led_desired"]), melody_seq=int(state["melody_seq"]))

@app.errorhandler(mysql.connector.Error)
def database_error(error):
    app.logger.error("Database request failed")
    return "Database unavailable; check MySQL and credentials.", 503

if __name__ == "__main__":
    # Only for a trusted, isolated teaching LAN. No public exposure.
    app.run(host="0.0.0.0", port=5000, debug=False)
