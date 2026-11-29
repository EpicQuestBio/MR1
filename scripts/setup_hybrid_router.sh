#!/usr/bin/env bash
# Created by Lawrence R. Kincheloe III / Molecular Reality Corp (2026).
# SPDX-License-Identifier: CC0-1.0
#
# setup_hybrid_router.sh: Setup and build helper for the MR1 hybrid auto-routing toolchain.
# Fetches and compiles:
#   1. KiCadRoutingTools (drandyhaas/KiCadRoutingTools)
#   2. trouting (TommyHolt/trouting)
#   3. OpenAutoRouter (semmelrinde/OpenAutoRouter)

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd "${SCRIPT_DIR}/.." && pwd)"

ROUTER_DIR="${KICAD_HYBRID_ROUTER_DIR:-"${HOME}/.local/share/kicad-hybrid-router"}"
mkdir -p "${ROUTER_DIR}"

echo "================================================================="
echo " MR1 Hybrid Auto-Router Setup"
echo " Target Directory: ${ROUTER_DIR}"
echo "================================================================="

clone_or_update() {
    local name="$1"
    local repo_url="$2"
    local target_path="${ROUTER_DIR}/${name}"

    if [ -d "${target_path}/.git" ]; then
        echo "[*] Updating ${name}..."
        git -C "${target_path}" pull --ff-only || {
            echo "[!] Git pull failed for ${name}; retaining current checkout."
        }
    else
        echo "[*] Cloning ${name} (${repo_url})..."
        git clone --depth 1 "${repo_url}" "${target_path}"
    fi
}

# 1. KiCadRoutingTools
clone_or_update "KiCadRoutingTools" "https://github.com/drandyhaas/KiCadRoutingTools.git"

# 2. trouting
clone_or_update "trouting" "https://github.com/TommyHolt/trouting.git"

# 3. OpenAutoRouter
clone_or_update "OpenAutoRouter" "https://github.com/semmelrinde/OpenAutoRouter.git"

echo ""
echo "--- Compiling Acceleration Cores ---"

# Build KiCadRoutingTools Rust core if cargo is available
if command -v cargo &>/dev/null; then
    KRT_DIR="${ROUTER_DIR}/KiCadRoutingTools"
    if [ -f "${KRT_DIR}/Cargo.toml" ]; then
        echo "[*] Building KiCadRoutingTools Rust core via cargo..."
        (cd "${KRT_DIR}" && cargo build --release) || echo "[!] Cargo build failed for KiCadRoutingTools"
    elif [ -d "${KRT_DIR}/rust_router" ] && [ -f "${KRT_DIR}/rust_router/Cargo.toml" ]; then
        echo "[*] Building rust_router module..."
        (cd "${KRT_DIR}/rust_router" && cargo build --release) || echo "[!] Cargo build failed for rust_router"
    fi
else
    echo "[!] cargo not found on PATH. KiCadRoutingTools will use interpreted Python fallback."
fi

# Build trouting C acceleration if gcc/clang is available
TROUTING_DIR="${ROUTER_DIR}/trouting"
if [ -d "${TROUTING_DIR}" ]; then
    if [ -f "${TROUTING_DIR}/setup.py" ] || [ -f "${TROUTING_DIR}/CMakeLists.txt" ]; then
        echo "[*] Compiling trouting engine extensions..."
        if [ -f "${TROUTING_DIR}/CMakeLists.txt" ] && command -v cmake &>/dev/null; then
            mkdir -p "${TROUTING_DIR}/build"
            (cd "${TROUTING_DIR}/build" && cmake .. -DCMAKE_BUILD_TYPE=Release && make -j"$(nproc)") || true
        fi
    fi
fi

chmod +x "${SCRIPT_DIR}/hybrid_route.py"

echo ""
echo "================================================================="
echo " Hybrid Router Toolchain Configured!"
echo " Orchestrator: ${REPO_ROOT}/scripts/hybrid_route.py"
echo " Installation Directory: ${ROUTER_DIR}"
echo ""
echo " Run Preflight Check:"
echo "   ${REPO_ROOT}/scripts/hybrid_route.py Pump/Pump.kicad_pcb --preflight-only"
echo "================================================================="
