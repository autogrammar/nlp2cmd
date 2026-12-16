#!/usr/bin/env bash
# Install and verify the desktop tools needed for the current Linux session.
set -euo pipefail

if (( $# )); then
    case "$1" in
        -h|--help)
            printf '%s\n' 'Usage: install_desktop_tools.sh' 'Install tools for the current Linux desktop session.'
            exit 0 ;;
        *)
            printf 'Unsupported argument: %s\n' "$1" >&2
            exit 2 ;;
    esac
fi

tools=(xdotool wmctrl)
if [[ "${XDG_SESSION_TYPE:-}" == wayland || -n "${WAYLAND_DISPLAY:-}" ]]; then
    tools=(ydotool xdotool)
fi

missing=()
for tool in "${tools[@]}"; do
    command -v "$tool" >/dev/null || missing+=("$tool")
done

if (( ${#missing[@]} )); then
    if command -v apt-get >/dev/null; then
        sudo apt-get update
        sudo apt-get install -y -- "${missing[@]}"
    elif command -v dnf >/dev/null; then
        sudo dnf install -y -- "${missing[@]}"
    elif command -v pacman >/dev/null; then
        sudo pacman -S --needed -- "${missing[@]}"
    else
        printf 'Install these desktop tools with your package manager: %s\n' "${missing[*]}" >&2
        exit 1
    fi
fi

for tool in "${tools[@]}"; do
    if ! command -v "$tool" >/dev/null; then
        printf '%s is unavailable after installation.\n' "$tool" >&2
        exit 1
    fi
done
printf 'Desktop tools available: %s\n' "${tools[*]}"
