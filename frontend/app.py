"""
Flask 前端 —— GEO 文章生成助手。
"""

from __future__ import annotations

import logging
import os

import requests
from dotenv import load_dotenv
from flask import Flask, jsonify, render_template, request

load_dotenv()

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("frontend")

app = Flask(__name__)
API_BASE = os.getenv("API_BASE", "http://localhost:8000")


# ─── 页面路由 ───

@app.route("/")
def index():
    return render_template("index.html")


@app.route("/article/<int:article_id>")
def article_detail(article_id):
    try:
        resp = requests.get(f"{API_BASE}/api/v1/articles/history/{article_id}", timeout=10)
        data = resp.json()
        if "raw_markdown" not in data:
            return render_template("index.html", error="文章不存在")
        return render_template("article.html", article=data)
    except Exception as e:
        return render_template("index.html", error=str(e))


# ─── API 代理 ───

@app.route("/api/generate", methods=["POST"])
def generate():
    data = request.json
    try:
        resp = requests.post(f"{API_BASE}/api/v1/articles/generate", json=data, timeout=180)
        return jsonify(resp.json())
    except requests.exceptions.ConnectionError:
        return jsonify({"status_code": 500, "success": False, "error_code": "CONNECTION_ERROR", "message": f"无法连接到后端服务 {API_BASE}"}), 500
    except Exception as e:
        return jsonify({"status_code": 500, "success": False, "error_code": "PROXY_ERROR", "message": str(e)}), 500


@app.route("/api/options", methods=["GET"])
def options():
    try:
        resp = requests.get(f"{API_BASE}/api/v1/articles/options", timeout=10)
        return jsonify(resp.json())
    except Exception:
        return jsonify({"directions": [], "styles": []})


@app.route("/api/history", methods=["GET"])
def history():
    try:
        resp = requests.get(f"{API_BASE}/api/v1/articles/history", timeout=10)
        return jsonify(resp.json())
    except Exception:
        return jsonify({"articles": []})


@app.route("/api/history/<int:article_id>", methods=["GET", "DELETE"])
def history_detail(article_id):
    if request.method == "DELETE":
        try:
            resp = requests.delete(f"{API_BASE}/api/v1/articles/history/{article_id}", timeout=10)
            return jsonify(resp.json()), resp.status_code
        except Exception as e:
            return jsonify({"success": False, "message": str(e)}), 500
    try:
        resp = requests.get(f"{API_BASE}/api/v1/articles/history/{article_id}", timeout=10)
        return jsonify(resp.json())
    except Exception as e:
        return jsonify({"error": str(e)}), 500


if __name__ == "__main__":
    port = int(os.getenv("FLASK_PORT", 5000))
    logger.info("🚀 启动前端 at http://0.0.0.0:%d", port)
    logger.info("   后端地址: %s", API_BASE)
    app.run(host="0.0.0.0", port=port, debug=True)
