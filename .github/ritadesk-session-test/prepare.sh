#!/usr/bin/env bash
set -euo pipefail
role=$1
case "$role" in target|controller) ;; *) exit 2;; esac
cd "$GITHUB_WORKSPACE/.github/ritadesk-session-test"
sha256sum -c "$RUNNER_TEMP/qa-package.sha256"
docker build -t ritadesk-qa . > "$RUNNER_TEMP/image.log" 2>&1
docker run -d --name rd-qa --hostname "qa-$role" --shm-size 160m --security-opt no-new-privileges ritadesk-qa sleep infinity >/dev/null
docker cp "$RUNNER_TEMP/ritadesk.deb" rd-qa:/tmp/ritadesk.deb
docker cp canvas.py rd-qa:/tmp/canvas.py
docker exec rd-qa sh -ec 'dbus-uuidgen --ensure=/etc/machine-id; apt-get -qq update; apt-get -yq --no-install-recommends install /tmp/ritadesk.deb >/tmp/package.log 2>&1; test "$(dpkg-query -W -f="\${Version}" ritadesk)" = 1.5.1; install -o rd -g rd -m700 -d /tmp/rd-runtime /tmp/ritadesk-test'
screen=800x600
if [[ "$role" = controller ]]; then screen=1440x1000; fi
docker exec -d -u rd -e HOME=/home/rd rd-qa Xvfb :0 -screen 0 "${screen}x24" -nolisten tcp
docker exec -d -u rd -e HOME=/home/rd -e DISPLAY=:0 -e USER=rd -e XDG_RUNTIME_DIR=/tmp/rd-runtime -e XDG_SESSION_TYPE=x11 -e ROLE="$role" rd-qa dbus-run-session -- sh -ec '
 openbox >/tmp/openbox.log 2>&1 &
 if [ "$ROLE" = target ]; then python3 /tmp/canvas.py >/tmp/canvas.log 2>&1 & fi
 exec ritadesk --server >/tmp/server.log 2>&1'
