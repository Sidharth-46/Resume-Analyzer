"""
Flask API for the Resume Analyzer ATS.

Endpoints:
    POST /upload_resume — Upload a PDF resume.
    POST /analyze       — Analyze the uploaded resume against required skills.
    GET  /health        — Service health check.
    GET  /              — Web UI dashboard.
"""

import os
import traceback
from typing import Any

from flask import Flask, jsonify, render_template, request
from werkzeug.utils import secure_filename

from config import (
    ALLOWED_EXTENSIONS,
    FLASK_DEBUG,
    FLASK_HOST,
    FLASK_PORT,
    UPLOAD_DIR,
)
from src.analyzer import Analyzer
from src.logger import get_logger

logger = get_logger(__name__)

app = Flask(__name__)
app.config["UPLOAD_FOLDER"] = UPLOAD_DIR
app.config["MAX_CONTENT_LENGTH"] = 16 * 1024 * 1024  # 16 MB max upload

# Global analyzer instance
analyzer = Analyzer()

# Keep track of the most recently uploaded resume for the /analyze flow
_LATEST_UPLOAD_PATH = None


def allowed_file(filename: str) -> bool:
    """Check if the uploaded file has an allowed extension."""
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS


# ---------------------------------------------------------------------------
# Web UI
# ---------------------------------------------------------------------------

@app.route("/", methods=["GET"])
def index() -> str:
    """Serve the web UI dashboard."""
    return render_template("index.html")


# ---------------------------------------------------------------------------
# API Endpoints
# ---------------------------------------------------------------------------

@app.route("/upload_resume", methods=["POST"])
def upload_resume() -> tuple:
    """
    Upload a PDF resume.

    Expected: multipart/form-data with a 'resume' file field.

    Returns:
        JSON response with success status and file info.
    """
    global _LATEST_UPLOAD_PATH

    if "resume" not in request.files:
        return jsonify({"success": False, "error": "No resume file part in the request"}), 400

    file = request.files["resume"]
    if file.filename == "":
        return jsonify({"success": False, "error": "No file selected for uploading"}), 400

    if file and allowed_file(file.filename):
        filename = secure_filename(file.filename)
        filepath = os.path.join(app.config["UPLOAD_FOLDER"], filename)
        file.save(filepath)

        _LATEST_UPLOAD_PATH = filepath
        logger.info("Resume uploaded successfully: %s", filepath)

        return jsonify({
            "success": True,
            "message": "Resume successfully uploaded",
            "filename": filename,
        }), 200
    else:
        return jsonify({
            "success": False,
            "error": "Allowed file types are PDF",
        }), 400


@app.route("/analyze", methods=["POST"])
def analyze() -> tuple:
    """
    Analyze the most recently uploaded resume against required skills.

    Request JSON:
        {
            "required_skills": ["c", "c++", "java", "python", ".net"]
        }

    Response JSON:
        {
            "success": true,
            "report": {
                "candidate_name": "...",
                "skill_match_percentage": 80.0,
                "matched_skills": [...],
                "missing_skills": [...],
                "explanation": "...",
                "resume_details": {...}
            }
        }
    """
    global _LATEST_UPLOAD_PATH

    try:
        # Validate request
        if not request.is_json:
            return jsonify({
                "success": False,
                "error": "Request must be JSON. Set Content-Type: application/json.",
            }), 400

        data: dict = request.get_json(silent=True) or {}
        required_skills = data.get("required_skills")

        if not required_skills:
            return jsonify({
                "success": False,
                "error": "Missing or empty 'required_skills' field.",
                "example": {"required_skills": ["c", "c++", "java", "python", ".net"]},
            }), 400

        if not isinstance(required_skills, list):
            return jsonify({
                "success": False,
                "error": "'required_skills' must be a list of strings.",
            }), 400

        if not _LATEST_UPLOAD_PATH or not os.path.exists(_LATEST_UPLOAD_PATH):
            return jsonify({
                "success": False,
                "error": "No resume uploaded yet. Please upload a PDF resume first via POST /upload_resume.",
            }), 400

        logger.info("POST /analyze — skills=%s, file=%s", required_skills, _LATEST_UPLOAD_PATH)

        # Run analysis
        report = analyzer.analyze_pdf(_LATEST_UPLOAD_PATH, required_skills)

        return jsonify({
            "success": True,
            "report": report,
        }), 200

    except FileNotFoundError as e:
        logger.error("File not found: %s", str(e))
        return jsonify({"success": False, "error": str(e)}), 404

    except ValueError as e:
        logger.error("Validation error: %s", str(e))
        return jsonify({"success": False, "error": str(e)}), 400

    except Exception as e:
        logger.error("Unexpected error in /analyze: %s\n%s", str(e), traceback.format_exc())
        return jsonify({
            "success": False,
            "error": f"Internal server error: {str(e)}",
        }), 500


@app.route("/health", methods=["GET"])
def health() -> tuple:
    """
    Health check endpoint.
    """
    return jsonify({
        "status": "healthy",
    }), 200


# ---------------------------------------------------------------------------
# Error handlers
# ---------------------------------------------------------------------------

@app.errorhandler(404)
def not_found(error: Any) -> tuple:
    """Handle 404 errors."""
    return jsonify({"success": False, "error": "Endpoint not found."}), 404


@app.errorhandler(405)
def method_not_allowed(error: Any) -> tuple:
    """Handle 405 errors."""
    return jsonify({"success": False, "error": "Method not allowed."}), 405


@app.errorhandler(500)
def internal_error(error: Any) -> tuple:
    """Handle 500 errors."""
    return jsonify({"success": False, "error": "Internal server error."}), 500


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    logger.info("Starting Resume Analyzer ATS on %s:%d", FLASK_HOST, FLASK_PORT)
    app.run(host=FLASK_HOST, port=FLASK_PORT, debug=FLASK_DEBUG)
