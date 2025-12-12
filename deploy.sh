#!/usr/bin/env bash
set -euo pipefail

IMAGE_NAME="railway-booking"
LOCAL_TAG="local"
REGISTRY="cr.yandex/crpoqo4pfv73emc3lt9b"
REMOTE_TAG="latest"

echo "🔨 Сборка образа..."
docker build -t "${IMAGE_NAME}:${LOCAL_TAG}" .

echo "🏷 Тегирование образа..."
docker tag "${IMAGE_NAME}:${LOCAL_TAG}" "${REGISTRY}/${IMAGE_NAME}:${REMOTE_TAG}"

echo "🚀 Отправка образа в registry..."
docker push "${REGISTRY}/${IMAGE_NAME}:${REMOTE_TAG}"

echo "🧹 Удаление локальных образов..."
docker rmi "${IMAGE_NAME}:${LOCAL_TAG}" "${REGISTRY}/${IMAGE_NAME}:${REMOTE_TAG}" \
  || echo "ℹ️ Образы удалены"

echo "✅ Готово!"
echo
read -rp "Нажми Enter, чтобы закрыть окно..." _
