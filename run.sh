#!/usr/bin/env bash
# Atalho para abrir o projeto no Ren'Py 8.6.2 baixado em ~/renpy-sdk.
SDK="$HOME/renpy-sdk/renpy-8.6.2-sdk/renpy.sh"
exec "$SDK" "$(cd "$(dirname "$0")" && pwd)" "$@"
