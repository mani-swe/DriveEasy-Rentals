import os
import tempfile
from pathlib import Path
from flask import Flask, jsonify, render_template, request
from src.extractor import DEFAULT_MODEL, ExtractionError, extract_document

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 5 * 1024 * 1024  # 5 MB upload cap


@app.route("/")
def index():
    return render_template("index.html", model_name=DEFAULT_MODEL)


@app.route("/health", methods=["GET"])
def health():
    return jsonify({
        "status": "ok",
        "service": "driveeasy-extraction-service",
        "model": os.getenv("GROQ_MODEL", DEFAULT_MODEL),
    }), 200


@app.route("/api/extract", methods=["POST"])
def api_extract():
    uploaded = request.files.get("document")
    if not uploaded or not uploaded.filename:
        return jsonify({
            "status": "error",
            "error_code": "NO_INPUT",
            "message": "Please upload a .txt or .pdf file.",
        }), 400

    original_name = Path(uploaded.filename).name
    suffix = Path(original_name).suffix.lower()
    tmp_path = None
    try:
        with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
            uploaded.save(tmp.name)
            tmp_path = Path(tmp.name)

        data = extract_document(tmp_path)
        data["doc_id"] = Path(original_name).stem
        return jsonify({"status": "success", "source": original_name, "data": data})
    except ExtractionError as exc:
        return jsonify(exc.to_dict()), 422
    finally:
        if tmp_path and tmp_path.exists():
            tmp_path.unlink()


if __name__ == "__main__":
    app.run(debug=True)