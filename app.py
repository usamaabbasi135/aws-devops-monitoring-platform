
from flask import Flask, jsonify, request
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import text, URL
import os
import platform
from datetime import datetime, timezone

app = Flask(__name__)

APP_NAME = "DevOps Infrastructure Portal"
APP_VERSION = "1.0.1"

# Database configuration
database_url = URL.create(
    drivername="postgresql+psycopg",
    username=os.environ["POSTGRES_USER"],
    password=os.environ["POSTGRES_PASSWORD"],
    host=os.getenv("DB_HOST", "db"),
    port=int(os.getenv("DB_PORT", "5432")),
    database=os.environ["POSTGRES_DB"]
)

app.config["SQLALCHEMY_DATABASE_URI"] = database_url
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db = SQLAlchemy(app)


# Database model
class Deployment(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    version = db.Column(db.String(50), nullable=False)
    environment = db.Column(db.String(50), nullable=False)
    hostname = db.Column(db.String(255), nullable=False)
    deployed_at = db.Column(
        db.DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc)
    )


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
            <p>Powered by Flask, Docker, PostgreSQL and AWS EC2</p>
            <p>Deployment Pipeline: GitHub</p>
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


@app.route("/ready")
def ready():
    try:
        db.session.execute(text("SELECT 1"))
        return jsonify({
            "status": "ready",
            "database": "connected"
        }), 200
    except Exception:
        app.logger.exception("Database readiness check failed")
        db.session.rollback()
        return jsonify({
            "status": "not_ready",
            "database": "disconnected"
        }), 503


@app.route("/api/db/health")
def db_health():
    try:
        db.session.execute(text("SELECT 1"))
        return jsonify({
            "database": "PostgreSQL",
            "status": "connected"
        }), 200
    except Exception:
        app.logger.exception("Database health check failed")
        db.session.rollback()
        return jsonify({
            "database": "PostgreSQL",
            "status": "disconnected"
        }), 503


@app.route("/api/deployments", methods=["GET"])
def get_deployments():
    deployments = Deployment.query.order_by(
        Deployment.id.desc()
    ).all()

    return jsonify([
        {
            "id": d.id,
            "version": d.version,
            "environment": d.environment,
            "hostname": d.hostname,
            "deployed_at": (
                d.deployed_at.isoformat()
                if d.deployed_at else None
            )
        }
        for d in deployments
    ])


@app.route("/api/deployments", methods=["POST"])
def create_deployment():
    data = request.get_json(silent=True) or {}

    version = data.get("version")
    environment = data.get("environment")

    if not version or not environment:
        return jsonify({
            "error": "version and environment are required"
        }), 400

    deployment = Deployment(
        version=version,
        environment=environment,
        hostname=platform.node()
    )

    try:
        db.session.add(deployment)
        db.session.commit()

        return jsonify({
            "message": "Deployment record created",
            "id": deployment.id,
            "version": deployment.version
        }), 201

    except Exception:
        db.session.rollback()
        app.logger.exception("Failed to create deployment record")
        return jsonify({
            "error": "Could not save deployment record"
        }), 500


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
