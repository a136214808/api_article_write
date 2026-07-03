"""
文章生成相关路由。
"""

from __future__ import annotations

import logging

from fastapi import APIRouter, HTTPException

from typing import List

from fastapi import APIRouter, HTTPException, Query

from app.models import ArticleRequest, ArticleResponse, ErrorResponse
from app.database import get_recent_articles, get_article_by_id, delete_article
from core.generator import generate_article, ArticleGenerationError

logger = logging.getLogger("article_api")

router = APIRouter(prefix="/api/v1/articles", tags=["articles"])


@router.post(
    "/generate",
    response_model=ArticleResponse,
    responses={
        200: {"description": "生成成功"},
        422: {"model": ErrorResponse, "description": "请求校验失败"},
        500: {"model": ErrorResponse, "description": "生成失败（配置缺失 / 模型连接异常 / 内部错误）"},
    },
    summary="生成 GEO 优化文章",
)
async def create_article(req: ArticleRequest) -> ArticleResponse:
    """生成文章主接口。"""
    try:
        logger.info(
            "生成文章 | query=%s | direction=%s | style=%s",
            req.query[:80], req.direction or "", req.style.value,
        )
        result = generate_article(req)
        logger.info("文章生成成功 | title=%s | words=%d", result.metadata.title, result.metadata.word_count)
        return result
    except ArticleGenerationError as e:
        logger.warning("文章生成失败: %s", e.message)
        raise HTTPException(status_code=500, detail={"error_code": "GENERATION_ERROR", "message": e.message})
    except HTTPException:
        raise
    except Exception as exc:
        logger.exception("文章生成内部错误")
        raise HTTPException(status_code=500, detail={"error_code": "INTERNAL_ERROR", "message": str(exc)})


@router.get("/options", summary="获取可选配置（方向/风格）")
async def get_options():
    from app.models import WritingDirection, WritingStyle
    return {
        "directions": [e.value for e in WritingDirection],
        "styles": [e.value for e in WritingStyle],
    }


@router.get("/history", summary="获取历史文章列表")
async def list_history(limit: int = Query(default=20, le=100)):
    """查询最近生成的文章列表（不含正文）。"""
    rows = get_recent_articles(limit)
    articles = []
    for row in rows:
        articles.append({
            "id": row["id"],
            "title": row["title"],
            "query": row["query"],
            "direction": row["direction"],
            "style": row["style"],
            "keywords": row["keywords"],
            "word_count": row["word_count"],
            "created_at": row["created_at"].strftime("%Y-%m-%d %H:%M") if row.get("created_at") else "",
        })
    return {"articles": articles}


@router.get("/history/{article_id}", summary="获取单篇文章详情")
async def get_history_detail(article_id: int):
    """查询单篇文章的完整内容。"""
    row = get_article_by_id(article_id)
    if not row:
        raise HTTPException(status_code=404, detail="文章不存在")
    return {
        "id": row["id"],
        "title": row["title"],
        "query": row["query"],
        "direction": row["direction"],
        "style": row["style"],
        "keywords": row["keywords"],
        "raw_markdown": row["raw_markdown"],
        "word_count": row["word_count"],
        "model_used": row["model_used"],
        "created_at": row["created_at"].strftime("%Y-%m-%d %H:%M") if row.get("created_at") else "",
    }


@router.delete("/history/{article_id}", summary="删除文章")
async def delete_history_article(article_id: int):
    """删除指定文章。"""
    ok = delete_article(article_id)
    if not ok:
        raise HTTPException(status_code=404, detail="文章不存在或删除失败")
    return {"success": True, "message": "删除成功"}
