
from flask import Flask, jsonify
import os
import platform
from datetime import datetime, timezone

app = Flask(__name__)

APP_NAME = "DevOps Infrastructure Portal"
APP_VERSION = "1.0.1"


@app.route("/")
def home():
    return f"""
    <!DOCTYPE html>
    <html>
    <head>
        <title>{APP_NAME}</title>
        <style>
            body {{
                background: #111827;
                color: white;
                font-family: Arial, sans-serif;
                text-align: center;
                padding-top: 100px;
            }}
            .card {{
                background: #1f2937;
                padding: 35px;
                margin: auto;
                max-width: 550px;
                border-radius: 12px;
            }}
            .status {{
                color: #4ade80;
                font-weight: bold;
            }}
        </style>
    </head>
    <body>
        <div class="card">
            <h1>{APP_NAME}</h1>
            <p>Welcome to our AWS DevOps project!</p>
            <p class="status">Application Status: Running</p>
            <p>Version: {APP_VERSION}</p>
            <p>Powered by Python Flask, Docker and AWS EC2</p>
            <p>Deployment Pipeline: Github</p>
        </div>
    </body>
    </html>
    """


@app.route("/health")
def health():
    return jsonify({
        "status": "healthy",
        "application": APP_NAME,
        "timestamp": datetime.now(timezone.utc).isoformat()
    })


@app.route("/api/info")
def info():
    return jsonify({
        "application": APP_NAME,
        "version": APP_VERSION,
        "environment": os.getenv("APP_ENV", "development"),
        "hostname": platform.node(),
        "python_version": platform.python_version()
    })


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
