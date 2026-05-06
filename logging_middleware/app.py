import sys
import os

# Allow access to parent directory
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from flask import Flask, request, jsonify, g
import time
import logging

from utils.logger import Log
from vehicle_maintenance_scheduler.routes.scheduler import scheduler_bp

# Disable default Flask logging
log = logging.getLogger('werkzeug')
log.disabled = True

app = Flask(__name__)
app.logger.handlers.clear()

# Register blueprint
app.register_blueprint(scheduler_bp)

@app.before_request
def before_request():
    g.start_time = time.time()
    Log("backend", "info", "route", f"Incoming request: {request.method} {request.path}")

@app.after_request
def after_request(response):
    try:
        latency = (time.time() - g.start_time) * 1000
    except:
        latency = 0

    Log("backend", "info", "route", f"Outgoing response: {response.status_code} - Latency: {latency:.2f} ms")
    return response

@app.route("/")
def index():
    return jsonify({"message": "API running"})

if __name__ == "__main__":
    Log("backend", "info", "service", "Starting Flask server")
    app.run(host="0.0.0.0", port=5000, debug=False)