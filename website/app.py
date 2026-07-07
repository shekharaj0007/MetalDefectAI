"""Metal Surface Defect Detection — web application."""

from __future__ import annotations

import json
from pathlib import Path

from flask import Flask, jsonify, render_template, request, send_file, abort
from werkzeug.utils import secure_filename

from config import DATASET_DIR, DEFECT_CLASSES, MODEL_PATH, SPLITS
from model.classifier import get_classifier

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 16 * 1024 * 1024

DEFECT_INFO_PATH = Path(__file__).parent / "data" / "defect_info.json"


def load_defect_info() -> dict:
    with open(DEFECT_INFO_PATH, encoding="utf-8") as f:
        return json.load(f)


def count_dataset() -> dict:
    stats: dict = {"total": 0, "splits": {}, "categories": {}}
    for split in SPLITS:
        split_dir = DATASET_DIR / split
        split_count = 0
        stats["splits"][split] = {}
        if not split_dir.exists():
            continue
        for category in DEFECT_CLASSES:
            cat_dir = split_dir / category
            count = len(list(cat_dir.glob("*"))) if cat_dir.exists() else 0
            stats["splits"][split][category] = count
            split_count += count
            stats["categories"][category] = stats["categories"].get(category, 0) + count
        stats["splits"][split]["total"] = split_count
        stats["total"] += split_count
    return stats


def safe_dataset_path(split: str, category: str, filename: str) -> Path | None:
    if split not in SPLITS or category not in DEFECT_CLASSES:
        return None
    safe_name = secure_filename(filename)
    if safe_name != filename:
        return None
    full = (DATASET_DIR / split / category / safe_name).resolve()
    try:
        full.relative_to(DATASET_DIR.resolve())
    except ValueError:
        return None
    if not full.is_file():
        return None
    return full


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/api/stats")
def api_stats():
    stats = count_dataset()
    classifier = get_classifier()
    return jsonify({
        "dataset": stats,
        "defect_types": len(DEFECT_CLASSES),
        "categories": DEFECT_CLASSES,
        "model_ready": classifier.is_ready,
        "model_path": str(MODEL_PATH),
    })


@app.route("/api/defects")
def api_defects():
    return jsonify(load_defect_info())


@app.route("/api/defects/<name>")
def api_defect_detail(name: str):
    info = load_defect_info()
    key = next((k for k in info if k.lower() == name.lower()), None)
    if not key:
        abort(404)
    return jsonify(info[key])


@app.route("/api/gallery/<category>")
def api_gallery(category: str):
    if category not in DEFECT_CLASSES:
        abort(404)
    split = request.args.get("split", "train")
    limit = min(int(request.args.get("limit", 12)), 50)
    if split not in SPLITS:
        abort(400)

    cat_dir = DATASET_DIR / split / category
    if not cat_dir.exists():
        return jsonify({"images": [], "total": 0})

    files = sorted(f.name for f in cat_dir.iterdir() if f.is_file())
    images = [
        {
            "filename": fn,
            "url": f"/api/images/{split}/{category}/{fn}",
        }
        for fn in files[:limit]
    ]
    return jsonify({"images": images, "total": len(files), "category": category, "split": split})


@app.route("/api/images/<split>/<category>/<filename>")
def api_image(split: str, category: str, filename: str):
    path = safe_dataset_path(split, category, filename)
    if not path:
        abort(404)
    return send_file(path)


@app.route("/api/predict", methods=["POST"])
def api_predict():
    classifier = get_classifier()
    if not classifier.is_ready:
        return jsonify({
            "error": "Model not trained yet. Run: python -m model.train",
            "model_ready": False,
        }), 503

    if "image" not in request.files:
        return jsonify({"error": "No image uploaded. Use field name 'image'."}), 400

    file = request.files["image"]
    if not file.filename:
        return jsonify({"error": "Empty filename."}), 400

    try:
        result = classifier.predict_bytes(file.read())
    except Exception as exc:
        return jsonify({"error": f"Prediction failed: {exc}"}), 400

    defect_info = load_defect_info()
    details = defect_info.get(result["predicted_class"], {})
    return jsonify({**result, "details": details, "model_ready": True})


if __name__ == "__main__":
    app.run(debug=False, host="0.0.0.0", port=8080)
