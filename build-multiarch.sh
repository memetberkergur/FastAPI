#!/usr/bin/env bash
set -e

# --------------------------------
# Ayarlar
# --------------------------------
IMAGE_BASENAME="epics-api"
TAG="latest"

# --------------------------------
# Buildx builder kontrolü
# --------------------------------
if ! docker buildx inspect local-builder > /dev/null 2>&1; then
    echo "🧱 Buildx builder oluşturuluyor..."
    docker buildx create --name local-builder --use
else
    docker buildx use local-builder
fi

# --------------------------------
# 64-bit (amd64) build
# --------------------------------
echo "🚀 64-bit (amd64) imaj oluşturuluyor..."
docker buildx build \
    --platform linux/amd64 \
    -t ${IMAGE_BASENAME}:amd64-${TAG} \
    --load \
    .

# --------------------------------
# 32-bit (i386) build
# --------------------------------
echo "🚀 32-bit (i386) imaj oluşturuluyor..."
docker buildx build \
    --platform linux/386 \
    -t ${IMAGE_BASENAME}:i386-${TAG} \
    --load \
    .

echo "✅ Tüm imajlar başarıyla oluşturuldu:"
echo "   - ${IMAGE_BASENAME}:amd64-${TAG}"
echo "   - ${IMAGE_BASENAME}:i386-${TAG}"
