#!/bin/bash
# ============================================
# Article Writing API — 初始化 MySQL 数据库和表
# ============================================
set -e

MYSQL_ROOT_PASSWORD="123456"
MYSQL_PORT="33406"
CONTAINER_NAME="mysql"

echo "📦 初始化 article_write 数据库..."

# 建库 + 建表
docker exec "$CONTAINER_NAME" mysql -uroot -p"$MYSQL_ROOT_PASSWORD" -e "
CREATE DATABASE IF NOT EXISTS article_write DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;

USE article_write;

CREATE TABLE IF NOT EXISTS articles (
    id           BIGINT AUTO_INCREMENT PRIMARY KEY,
    request_id   VARCHAR(32)   NOT NULL COMMENT '请求追踪ID',
    query        TEXT          NOT NULL COMMENT '用户原始Query',
    direction    VARCHAR(32)   NOT NULL COMMENT '写作方向',
    style        VARCHAR(32)   NOT NULL COMMENT '写作风格',
    keywords     JSON          NOT NULL COMMENT '目标关键词',
    title        VARCHAR(255)  NOT NULL COMMENT '文章标题',
    slug         VARCHAR(128)  NOT NULL COMMENT 'URL slug',
    raw_markdown MEDIUMTEXT    NOT NULL COMMENT '完整Markdown',
    word_count   INT           NOT NULL DEFAULT 0 COMMENT '总字数',
    model_used   VARCHAR(64)   NOT NULL DEFAULT '' COMMENT '使用的模型',
    geo_score    FLOAT         DEFAULT NULL COMMENT 'GEO评分',
    created_at   DATETIME      NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',

    INDEX idx_request_id (request_id),
    INDEX idx_created_at (created_at),
    INDEX idx_direction (direction)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='GEO文章存储表';
"

echo "✅ 数据库初始化完成"
echo "   数据库: article_write"
echo "   表:    articles"
