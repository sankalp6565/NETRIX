
from flask import Flask, render_template, jsonify
import psutil

app = Flask(__name__)

@app.route("/")
def dashboard():
    return render_template("index.html")


@app.route("/api/interfaces")
def get_interfaces():
    interfaces = list(psutil.net_if_addrs().keys())
    return jsonify({"interfaces": interfaces})


@app.route("/api/status")
def get_status():
    return jsonify({
        "status": "STANDBY",
        "total_packets": 0,
        "total_bytes": 0,
        "current_pps": 0,
        "total_alerts": 0,
        "monitoring": False
    })


@app.route("/api/health")
def health():
    return jsonify({
        "application": "NETRIX",
        "server": "running"
    })


if __name__ == "__main__":
    app.run(
        host="127.0.0.1",
        port=5000,
        debug=False
    )
