"""
FastAPI — GEO Article Writing API 入口。

模型参数从 .env 文件读取（MODEL_PORT / MODEL_NAME / API_KEY）。
路由按模块拆分在 app/routers/ 下。
"""

from __future__ import annotations

import logging
import time

from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.models import ErrorResponse
from app.routers.article import router as article_router

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)
logger = logging.getLogger("article_api")

app = FastAPI(
    title="GEO Article Writing API",
    description=(
        "基于用户 Query 自动生成 GEO 优化的高质量文章。\n\n"
        "## 请求参数\n"
        "- **query**: 写作需求\n"
        "- **direction**: 写作方向（技术解读 / 行业分析 / 消费者视角 等）\n"
        "- **style**: 写作风格（专业严谨 / 科普易懂 / 故事叙述 等）\n"
        "- **target_keywords**: 目标关键词列表\n\n"
        "## 模型配置\n"
        "模型参数从 .env 文件读取：\n"
        "- MODEL_PORT：完整 API 地址\n"
        "- MODEL_NAME：模型名\n"
        "- API_KEY：密钥\n\n"
        "## GEO 特性\n"
        "生成的结构化 Markdown 包含摘要、对比表、FAQ 等板块，"
        "便于 AI 搜索引擎检索并引用为参考文献。"
    ),
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(article_router)


# ──────────────────────── 全局中间件 ────────────────────────

@app.middleware("http")
async def log_requests(request: Request, call_next):
    start = time.time()
    response = await call_next(request)
    elapsed = round((time.time() - start) * 1000, 2)
    logger.info("%s %s → %s [%sms]", request.method, request.url.path, response.status_code, elapsed)
    return response


# ──────────────────────── 基础路由 ────────────────────────

@app.get("/")
async def root():
    return {"service": "GEO Article Writing API", "version": "1.0.0", "docs": "/docs", "health": "/health"}


@app.get("/health")
async def health():
    return {"status": "ok", "timestamp": time.time()}


# ──────────────────────── 异常处理器 ────────────────────────

@app.exception_handler(HTTPException)
async def http_exception_handler(request: Request, exc: HTTPException):
    if isinstance(exc.detail, dict):
        body = ErrorResponse(
            error_code=exc.detail.get("error_code", f"HTTP_{exc.status_code}"),
            message=exc.detail.get("message", "请求处理失败"),
        ).model_dump()
    else:
        body = ErrorResponse(
            error_code=f"HTTP_{exc.status_code}",
            message=str(exc.detail),
        ).model_dump()
    return JSONResponse(status_code=exc.status_code, content=body)


@app.exception_handler(Exception)
async def generic_exception_handler(request: Request, exc: Exception):
    logger.exception("未捕获的异常: %s", exc)
    return JSONResponse(
        status_code=500,
        content=ErrorResponse(error_code="INTERNAL_ERROR", message="服务器内部错误", detail=str(exc)).model_dump(),
    )


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True, log_level="info")
