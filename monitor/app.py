from flask import Flask, jsonify, render_template
import psutil, platform, time

app = Flask(__name__)

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/api/stats")
def stats():
    mem = psutil.virtual_memory()
    disk = psutil.disk_usage("/")
    return jsonify({
        "cpu": psutil.cpu_percent(interval=0.5),
        "cpu_cores": psutil.cpu_count(),
        "ram_percent": mem.percent,
        "ram_used_gb": round(mem.used / 1e9, 2),
        "ram_total_gb": round(mem.total / 1e9, 2),
        "disk_percent": disk.percent,
        "uptime_min": round((time.time() - psutil.boot_time()) / 60),
        "os": platform.platform(),
        "procesos": sorted(
            [p.info for p in psutil.process_iter(["name", "cpu_percent", "memory_percent"])],
            key=lambda x: x["memory_percent"] or 0, reverse=True)[:5],
    })

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
