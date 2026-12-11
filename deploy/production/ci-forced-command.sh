#!/bin/bash
set -euo pipefail
export PATH=/usr/sbin:/usr/bin:/sbin:/bin
case "$SSH_ORIGINAL_COMMAND" in
    probe) printf '%s\n' 'MPDEPLOY RESTRICTED SSH OK' ;;
    deploy) exec /usr/bin/sudo -n /usr/local/sbin/manshoorplus-ci-receive ;;
    *) echo 'Command not permitted' >&2; exit 64 ;;
esac
