#!/usr/bin/env bash
# Docker Engine + Compose plugin, on Fedora or Ubuntu.
# After a fresh install, log out and back in so the docker group applies.
set -euo pipefail

if [[ "$(id -u)" -eq 0 ]]; then
    SUDO=""
    TARGET_USER="${SUDO_USER:-root}"
else
    SUDO="sudo"
    TARGET_USER="$(id -un)"
fi

install_packages() {
    # shellcheck disable=SC1091
    . /etc/os-release
    case "${ID}" in
        fedora)
            ${SUDO} dnf -y install dnf-plugins-core
            ${SUDO} dnf config-manager --add-repo https://download.docker.com/linux/fedora/docker-ce.repo
            ${SUDO} dnf -y install \
                docker-ce docker-ce-cli containerd.io \
                docker-buildx-plugin docker-compose-plugin \
                xorg-x11-server-utils
            ;;
        ubuntu|debian)
            ${SUDO} apt-get update
            ${SUDO} apt-get install -y ca-certificates curl
            ${SUDO} install -m 0755 -d /etc/apt/keyrings
            ${SUDO} curl -fsSL "https://download.docker.com/linux/${ID}/gpg" -o /etc/apt/keyrings/docker.asc
            ${SUDO} chmod a+r /etc/apt/keyrings/docker.asc
            echo "deb [arch=$(dpkg --print-architecture) signed-by=/etc/apt/keyrings/docker.asc] https://download.docker.com/linux/${ID} ${VERSION_CODENAME} stable" \
                | ${SUDO} tee /etc/apt/sources.list.d/docker.list >/dev/null
            ${SUDO} apt-get update
            ${SUDO} apt-get install -y \
                docker-ce docker-ce-cli containerd.io \
                docker-buildx-plugin docker-compose-plugin \
                x11-xserver-utils
            ;;
        *)
            echo "Distribution non gérée (${ID}). Installe Docker Engine et le plugin compose, puis relance ce script." >&2
            exit 1
            ;;
    esac
    ${SUDO} systemctl enable --now docker
    if [[ "${TARGET_USER}" != "root" ]]; then
        ${SUDO} usermod -aG docker "${TARGET_USER}"
    fi
}

if ! command -v docker >/dev/null 2>&1 || ! docker compose version >/dev/null 2>&1; then
    install_packages
fi

if ! docker info >/dev/null 2>&1; then
    ${SUDO} systemctl enable --now docker
fi

if ! docker info >/dev/null 2>&1; then
    echo "Le démon Docker ne répond pas pour ${TARGET_USER}." >&2
    echo "Si le groupe docker vient d'être ajouté, ferme la session, reconnecte-toi, puis relance ./scripts/install-docker.sh." >&2
    exit 1
fi

echo "Docker est utilisable ($(docker --version), $(docker compose version))."

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "${ROOT}"

# Compose requires this variable. The check does not open a window.
if [[ -z "${XAUTHORITY_FILE:-}" ]]; then
    XAUTHORITY_FILE="${TMPDIR:-/tmp}/aar-empty-xauth"
    : > "${XAUTHORITY_FILE}"
    export XAUTHORITY_FILE
fi

echo "Construction de l'image et vérification de Crazyswarm 2..."
docker compose build
docker compose run --rm crazyswarm bash -c \
    'python3 -c "import cffirmware; print(\"cffirmware ok\")" && ros2 pkg prefix crazyflie_sim && ros2 pkg prefix crazyflie_examples'
echo "Installation OK : cffirmware, crazyflie_sim et crazyflie_examples sont disponibles."
