"""
数据库操作 —— 存储和查询生成的文章。
"""

from __future__ import annotations

import json
import logging
from datetime import datetime
from typing import List, Optional

import pymysql
from pymysql.cursors import DictCursor

logger = logging.getLogger("article_api.db")

# ── 数据库连接配置 ──
DB_CONFIG = {
    "host": "127.0.0.1",
    "port": 33306,
    "user": "root",
    "password": "123456",
    "database": "article_write",
    "charset": "utf8mb4",
}


def get_conn():
    """获取数据库连接。"""
    return pymysql.connect(**DB_CONFIG, cursorclass=DictCursor)


def save_article(
    request_id: str,
    query: str,
    direction: str,
    style: str,
    keywords: list,
    title: str,
    slug: str,
    raw_markdown: str,
    word_count: int,
    model_used: str,
    geo_score: Optional[float] = None,
) -> Optional[int]:
    """
    保存生成的文章到数据库，返回自增 ID，失败返回 None。
    """
    sql = """INSERT INTO articles
        (request_id, query, direction, style, keywords, title, slug,
         raw_markdown, word_count, model_used, geo_score, created_at)
    VALUES
        (%(request_id)s, %(query)s, %(direction)s, %(style)s, %(keywords)s,
         %(title)s, %(slug)s, %(raw_markdown)s, %(word_count)s, %(model_used)s,
         %(geo_score)s, %(created_at)s)"""

    params = {
        "request_id": request_id,
        "query": query,
        "direction": direction,
        "style": style,
        "keywords": json.dumps(keywords, ensure_ascii=False),
        "title": title,
        "slug": slug,
        "raw_markdown": raw_markdown,
        "word_count": word_count,
        "model_used": model_used,
        "geo_score": geo_score,
        "created_at": datetime.now(),
    }

    try:
        conn = get_conn()
        with conn.cursor() as cursor:
            cursor.execute(sql, params)
        conn.commit()
        article_id = cursor.lastrowid
        logger.info("文章已保存到数据库 | id=%s | title=%s", article_id, title)
        return article_id
    except Exception as e:
        logger.error("数据库保存失败: %s", e)
        return None
    finally:
        try:
            conn.close()
        except Exception:
            pass


def get_article_by_id(article_id: int) -> Optional[dict]:
    """根据 ID 查询文章。"""
    sql = "SELECT * FROM articles WHERE id = %s"
    try:
        conn = get_conn()
        with conn.cursor() as cursor:
            cursor.execute(sql, (article_id,))
            row = cursor.fetchone()
        return row
    except Exception as e:
        logger.error("数据库查询失败: %s", e)
        return None
    finally:
        try:
            conn.close()
        except Exception:
            pass


def delete_article(article_id: int) -> bool:
    """删除指定 ID 的文章，成功返回 True。"""
    sql = "DELETE FROM articles WHERE id = %s"
    try:
        conn = get_conn()
        with conn.cursor() as cursor:
            cursor.execute(sql, (article_id,))
        conn.commit()
        deleted = cursor.rowcount > 0
        if deleted:
            logger.info("文章已删除 | id=%s", article_id)
        return deleted
    except Exception as e:
        logger.error("数据库删除失败: %s", e)
        return False
    finally:
        try:
            conn.close()
        except Exception:
            pass


def get_recent_articles(limit: int = 20) -> List[dict]:
    """查询最近生成的文章列表（不含正文，只含元信息）。"""
    sql = """SELECT id, request_id, query, direction, style, keywords,
                    title, slug, word_count, model_used, geo_score, created_at
             FROM articles
             ORDER BY created_at DESC
             LIMIT %s"""
    try:
        conn = get_conn()
        with conn.cursor() as cursor:
            cursor.execute(sql, (limit,))
            rows = cursor.fetchall()
        return rows
    except Exception as e:
        logger.error("数据库查询失败: %s", e)
        return []
    finally:
        try:
            conn.close()
        except Exception:
            pass
