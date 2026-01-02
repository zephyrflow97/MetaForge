#!/bin/bash
# Build script for MetaGPT sandbox Docker image

set -e

echo "Building MetaGPT sandbox Docker image..."
docker build -f Dockerfile.sandbox -t metagpt-sandbox:latest .

echo "✓ Sandbox image built successfully: metagpt-sandbox:latest"
echo ""
echo "To verify the image:"
echo "  docker images | grep metagpt-sandbox"
echo ""
echo "To test the sandbox:"
echo "  docker run --rm -it metagpt-sandbox:latest bash"
