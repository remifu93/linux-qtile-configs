#!/bin/bash
set -eu
case "${1:-x11}" in
    wayland)
        export XDG_SESSION_TYPE=wayland XDG_CURRENT_DESKTOP=qtile
        exec qtile start -b wayland
        ;;
    x11) exec qtile start -b x11 ;;
    *) echo "Uso: $0 [x11|wayland]" >&2; exit 2 ;;
esac
