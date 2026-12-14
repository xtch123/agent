#!/bin/sh
# Only run in a disposable Linux container; exercises the real i686 candidate.
set -eu
test -f /.dockerenv || { echo 'Refusing to run outside a disposable Docker container' >&2; exit 1; }
test -d /fixtures
test -f /scripts/install-extra.sh
test ! -e /opt/monitor/monitor-agent
test ! -d /run/systemd/system
TARGET=i686-unknown-linux-musl
export TARGET
mkdir -p /tmp/mock-bin
cat > /tmp/mock-bin/curl <<'SH'
#!/bin/sh
set -eu
out=
url=
while [ "$#" -gt 0 ]; do
  case "$1" in
    -o) out=$2; shift 2 ;;
    --retry|--connect-timeout|--max-time) shift 2 ;;
    -*) shift ;;
    *) url=$1; shift ;;
  esac
done
case "$url" in
  https://github.com/xtch123/agent/releases/latest/download/SHA256SUMS|https://github.com/xtch123/agent/releases/latest/download/monitor-agent-i686-unknown-linux-musl) ;;
  *) echo "Unexpected fixture URL: $url" >&2; exit 1 ;;
esac
test -n "$out"
cp "/fixtures/$(basename "$url")" "$out"
if [ "$url" != "https://github.com/xtch123/agent/releases/latest/download/SHA256SUMS" ] && [ "$(printenv CORRUPT || echo 0)" = 1 ]; then
  printf 'corrupt fixture\n' >> "$out"
fi
SH
chmod 755 /tmp/mock-bin/curl
export PATH="/tmp/mock-bin:$PATH"
run_installer() { sh /scripts/install-extra.sh "$@"; }
check_process() {
  pid=$(cat /opt/monitor/.extra-agent.pid)
  kill -0 "$pid"
  test "$(readlink "/proc/$pid/exe")" = /opt/monitor/monitor-agent
}
check_config() {
  grep -Fx "MONITOR_SERVER=https://127.0.0.1:19999" /opt/monitor/agent.env
  grep -Fx "MONITOR_TOKEN=fixture-only-token" /opt/monitor/agent.env
  grep -Fx "MONITOR_IFACE=eth0" /opt/monitor/agent.env
  grep -Fx "MONITOR_INTERVAL=7" /opt/monitor/agent.env
  grep -Fx "MONITOR_INSECURE=0" /opt/monitor/agent.env
  test "$(cat /opt/monitor/.extra-agent)" = "$TARGET"
}
run_installer --server https://127.0.0.1:19999 --token fixture-only-token --iface eth0 --interval 7 --target "$TARGET"
check_process
check_config
old_pid=$(cat /opt/monitor/.extra-agent.pid)
run_installer --upgrade
check_process
check_config
new_pid=$(cat /opt/monitor/.extra-agent.pid)
test "$new_pid" != "$old_pid"
if CORRUPT=1 sh /scripts/install-extra.sh --upgrade; then
  echo 'Corrupted download was accepted' >&2
  exit 1
fi
check_process
check_config
test "$(cat /opt/monitor/.extra-agent.pid)" = "$new_pid"
mv /opt/monitor/.extra-agent /opt/monitor/.extra-agent.saved
if run_installer --upgrade; then
  echo 'Installer overwrote an unmarked Agent' >&2
  exit 1
fi
check_process
mv /opt/monitor/.extra-agent.saved /opt/monitor/.extra-agent
check_config
kill "$new_pid"
echo 'Real i686 install, upgrade, settings preservation, checksum rejection and unmarked Agent protection passed.'
