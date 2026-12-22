#!/usr/bin/env bash
# Record the facts of a Raspberry Pi (guide step 4). Run it ON the Pi over SSH:
#   bash pi_check.sh
# It writes pi_report_<hostname>.txt. Paste the important lines into devops/pi-setup.md.
out="pi_report_$(hostname).txt"
{
  echo "## date (UTC)";           date -u
  echo "## architecture";         uname -m            # must print aarch64
  echo "## os-release";           cat /etc/os-release
  echo "## model";                tr -d '\0' < /proc/device-tree/model 2>/dev/null; echo
  echo "## openssl version";      openssl version      # important for the networking team
  echo "## openssl ML-KEM";       openssl list -tls-groups 2>&1 | grep -i mlkem || echo "no ML-KEM group listed"
  echo "## apt policy openssl";   apt policy openssl 2>/dev/null | head -6
  echo "## python";               python3 --version
  echo "## docker";               docker --version 2>&1
  echo "## temperature";          vcgencmd measure_temp 2>&1
  echo "## throttled";            vcgencmd get_throttled 2>&1   # 0x0 means no throttling
  echo "## memory";               free -h
  echo "## disk";                 df -h /
} > "$out" 2>&1
echo "saved $out"
echo "architecture: $(uname -m)   (must be aarch64)"
grep -E "^OpenSSL|temp=|throttled=" "$out"
[ "$(uname -m)" = "aarch64" ] || echo "WARNING: this is not a 64-bit ARM system, do not record it as the Pi"
