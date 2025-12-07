#!/bin/bash

# Stop on error
set -e

echo "🚀 Starting Deployment..."

# 1. Check if .env exists
if [ ! -f .env ]; then
    echo "❌ Error: .env file not found!"
    echo "Please create .env file with your API keys first."
    exit 1
fi

# 2. Check if Docker is installed
if ! command -v docker &> /dev/null; then
    echo "📦 Docker not found. Installing Docker..."
    curl -fsSL https://get.docker.com -o get-docker.sh
    sh get-docker.sh
    sudo usermod -aG docker $USER
    echo "⚠️ Docker installed. You might need to log out and log back in."
fi

# 3. Check if Docker Compose is installed
if ! command -v docker-compose &> /dev/null; then
    echo "📦 Docker Compose not found. Installing..."
    sudo apt-get update
    sudo apt-get install -y docker-compose-plugin
fi

# 4. Build and Run
echo "🏗️ Building and Starting Container..."
docker compose up -d --build

echo "✅ Deployment Complete!"
echo "📜 Logs:"
docker compose logs -f
