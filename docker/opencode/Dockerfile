# OpenCode in a container, for running a coding agent against one project at a time.
#
# Ubuntu 24.04 matches Linux Mint 22, so the Python paths are the same as on the host
# and a project's existing venv/ works inside the container.
#
# Build (run-opencode.sh does this for you):
#   docker build --build-arg UID=$(id -u) --build-arg GID=$(id -g) -t opencode-agent .

FROM ubuntu:24.04

ARG UID=1000
ARG GID=1000

RUN apt-get update && apt-get install -y --no-install-recommends \
        ca-certificates curl git ripgrep tini \
        python3 python3-venv python3-pip python3-dev build-essential \
        nodejs npm \
    && rm -rf /var/lib/apt/lists/* \
    && pip3 install --break-system-packages --no-cache-dir uv

# Replace the image's default 'ubuntu' user with one matching the host user, so files
# the agent creates in the mounted project belong to you.
RUN userdel -r ubuntu 2>/dev/null || true \
    && (getent group "$GID" || groupadd -g "$GID" agent) \
    && useradd -m -u "$UID" -g "$GID" -s /bin/bash agent

USER agent
WORKDIR /home/agent

RUN curl -fsSL https://opencode.ai/v2/install | bash \
    && mkdir -p /home/agent/.local/share/opencode /home/agent/.claude /home/agent/.config/opencode

ENV PATH="/home/agent/.opencode/bin:/home/agent/.local/bin:${PATH}"

ENTRYPOINT ["/usr/bin/tini", "--", "opencode"]
