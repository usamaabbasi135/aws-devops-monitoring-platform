
#!/bin/bash

set -euo pipefail

echo "======================================"
echo " Installing Docker on Ubuntu"
echo "======================================"

# Check root privileges
if [ "$EUID" -ne 0 ]; then
    echo "Please run this script using sudo."
    exit 1
fi

# Verify Ubuntu
source /etc/os-release

if [ "$ID" != "ubuntu" ]; then
    echo "This script supports Ubuntu only."
    exit 1
fi

# Install prerequisites
echo "[1/5] Installing prerequisites..."

apt-get update

apt-get install -y ca-certificates curl

# Add Docker official GPG key
echo "[2/5] Configuring Docker repository..."

install -m 0755 -d /etc/apt/keyrings

curl -fsSL https://download.docker.com/linux/ubuntu/gpg \
    -o /etc/apt/keyrings/docker.asc

chmod a+r /etc/apt/keyrings/docker.asc

# Add Docker repository
echo \
"deb [arch=$(dpkg --print-architecture) signed-by=/etc/apt/keyrings/docker.asc] https://download.docker.com/linux/ubuntu \
$(. /etc/os-release && echo "${UBUNTU_CODENAME:-$VERSION_CODENAME}") stable" \
| tee /etc/apt/sources.list.d/docker.list > /dev/null

# Install Docker packages
echo "[3/5] Installing Docker Engine and Compose..."

apt-get update

apt-get install -y \
    docker-ce \
    docker-ce-cli \
    containerd.io \
    docker-buildx-plugin \
    docker-compose-plugin

# Enable and start Docker
echo "[4/5] Starting Docker service..."

systemctl enable docker
systemctl start docker

# Verify installation
echo "[5/5] Verifying installation..."

docker --version
docker compose version

systemctl is-active docker

echo "======================================"
echo " Docker installation completed!"
echo "======================================"
