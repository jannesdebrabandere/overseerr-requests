#!/bin/bash

# Deploy Overseerr Requests to Home Assistant
# Usage: ./deploy.sh [user@]host [path]
# Example: ./deploy.sh root@10.0.1.10 /config

HOST="${1:-root@10.0.1.10}"
CONFIG_PATH="${2:-/config}"

echo "Deploying Overseerr Requests to $HOST:$CONFIG_PATH"
echo "=================================================="

# Copy the entire component
scp -r custom_components/overseerr_requests "$HOST:$CONFIG_PATH/custom_components/"

if [ $? -eq 0 ]; then
    echo ""
    echo "✅ Successfully deployed!"
    echo ""
    echo "Next steps:"
    echo "1. Restart Home Assistant"
    echo "2. Go to Settings → Devices & Services"
    echo "3. Click the cogwheel on Overseerr Requests to test options"
else
    echo ""
    echo "❌ Deployment failed!"
    echo "Please check your SSH connection and try again."
fi

