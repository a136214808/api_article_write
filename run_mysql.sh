#!/bin/bash
# ============================================
# Life Game Backend v5 — MySQL 一键启动 + 建表
# ============================================
set -e

MYSQL_ROOT_PASSWORD="123456"
MYSQL_PORT="33406"
CONTAINER_NAME="mysql"
SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"

echo "🚀 启动 MySQL 容器..."

# 停止并删除旧容器
docker stop "$CONTAINER_NAME" 2>/dev/null || true
docker rm "$CONTAINER_NAME" 2>/dev/null || true

# 启动 MySQL 8.4
docker run -itd \
  --restart always \
  --name "$CONTAINER_NAME" \
  -e MYSQL_ROOT_PASSWORD="$MYSQL_ROOT_PASSWORD" \
  -e MYSQL_PASSWORD=123456 \
  -v ~/mysql-data:/var/lib/mysql \
  -p "$MYSQL_PORT":3306 \
  container-registry.oracle.com/mysql/community-server:8.4

echo "⏳ 等待 MySQL 就绪..."
for i in $(seq 1 30); do
  if docker exec "$CONTAINER_NAME" mysqladmin ping -uroot -p"$MYSQL_ROOT_PASSWORD" --silent 2>/dev/null; then
    echo "✅ MySQL 已就绪"
    break
  fi
  sleep 1
done
