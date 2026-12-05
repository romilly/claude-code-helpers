#!/usr/bin/env bash
# Run OpenCode in a container against one project.
#
#   run-opencode.sh PROJECT_DIR                         # interactive TUI
#   run-opencode.sh PROJECT_DIR run --auto "a task"     # unattended; args go to opencode
#
# The container sees only the project (read-write), your global CLAUDE.md and skills
# (read-only), and this directory's config (read-only). No SSH keys, git or gh
# credentials, or other files from your home directory are mounted, so the agent can
# commit but can't push, and can't reach other projects.
#
# Settings (environment variables):
#   HELPERS_DIR       claude-code-helpers clone (default ~/git/active/claude-code-helpers)
#   OPENCODE_MODEL    model to use, e.g. ollama/qwen4:32b-a3b-200k (default: as in
#                     opencode.json)
#   OPENCODE_TIMEOUT  stop the run after this long (default 4h; any `timeout` duration)
#   OPENCODE_MEMORY   memory limit (default 16g)
#   OPENCODE_CPUS     CPU limit (default 8)
#   REBUILD=1         rebuild the image, e.g. to pick up a new OpenCode release

set -euo pipefail

if [[ $# -lt 1 ]]; then
    echo "usage: $0 PROJECT_DIR [opencode arguments...]" >&2
    exit 2
fi

PROJECT=$(readlink -f "$1")
shift
HERE=$(dirname "$(readlink -f "$0")")
HELPERS=$(readlink -f "${HELPERS_DIR:-$HOME/git/active/claude-code-helpers}")
IMAGE=opencode-agent

if ! git -C "$PROJECT" rev-parse --is-inside-work-tree >/dev/null 2>&1; then
    echo "$PROJECT is not a git repository; refusing to let an agent loose on it." >&2
    exit 1
fi

if [[ "${REBUILD:-0}" == 1 ]]; then
    docker build --no-cache --build-arg UID="$(id -u)" --build-arg GID="$(id -g "$(id -un)")" \
        -t "$IMAGE" "$HERE"
elif ! docker image inspect "$IMAGE" >/dev/null 2>&1; then
    docker build --build-arg UID="$(id -u)" --build-arg GID="$(id -g "$(id -un)")" -t "$IMAGE" "$HERE"
fi

# A different model means a copy of the config with that model in it.
CONFIG="$HERE/opencode.json"
if [[ -n "${OPENCODE_MODEL:-}" ]]; then
    CONFIG=$(mktemp --suffix=.json)
    trap 'rm -f "$CONFIG"' EXIT
    python3 -c 'import json, sys
config = json.load(open(sys.argv[1]))
config["model"] = sys.argv[2]
json.dump(config, open(sys.argv[3], "w"), indent=2)' "$HERE/opencode.json" "$OPENCODE_MODEL" "$CONFIG"
    chmod 644 "$CONFIG"
fi

# Allocate a terminal only when there is one (not under cron).
TTY_FLAGS=()
[[ -t 0 && -t 1 ]] && TTY_FLAGS=(-it)

# The project is mounted at the same path as on the host, because the scripts in a
# venv/ have the venv's absolute path in their #! line.
timeout --foreground "${OPENCODE_TIMEOUT:-4h}" docker run --rm "${TTY_FLAGS[@]}" \
    --name "opencode-$(basename "$PROJECT")-$$" \
    --add-host=host.docker.internal:host-gateway \
    --memory "${OPENCODE_MEMORY:-16g}" --cpus "${OPENCODE_CPUS:-8}" --pids-limit 1024 \
    --cap-drop ALL --security-opt no-new-privileges \
    -e GIT_AUTHOR_NAME="$(git config user.name)" \
    -e GIT_AUTHOR_EMAIL="$(git config user.email)" \
    -e GIT_COMMITTER_NAME="$(git config user.name)" \
    -e GIT_COMMITTER_EMAIL="$(git config user.email)" \
    -v "$PROJECT:$PROJECT" -w "$PROJECT" \
    -v "$HELPERS/resources/CLAUDE.md:/home/agent/.claude/CLAUDE.md:ro" \
    -v "$HELPERS/resources/skills:/home/agent/.claude/skills:ro" \
    -v "$CONFIG:/etc/opencode/opencode.json:ro" \
    -v "$HERE/unattended.md:/home/agent/.config/opencode/unattended.md:ro" \
    -v opencode-agent-data:/home/agent/.local/share/opencode \
    "$IMAGE" "$@"
