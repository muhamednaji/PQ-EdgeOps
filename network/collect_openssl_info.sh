#!/usr/bin/env bash
# Collect the OpenSSL / OS facts the networking team needs (guide step 3).
# Run it on every device (your laptop AND the Raspberry Pi):   bash collect_openssl_info.sh
# It writes openssl_info_<hostname>.txt. Paste the content into docs/network-decision.md.
out="openssl_info_$(hostname).txt"
{
  echo "## date (UTC)";            date -u
  echo "## machine";               uname -srm
  echo "## os-release";            cat /etc/os-release 2>/dev/null
  echo "## openssl version";       openssl version
  echo "## kem algorithms";        openssl list -kem-algorithms 2>&1
  echo "## tls groups";            openssl list -tls-groups 2>&1
  echo "## apt policy openssl";    apt policy openssl 2>/dev/null | head -6
  echo "## python ssl";            python3 -c "import ssl; print(ssl.OPENSSL_VERSION)" 2>&1
  if command -v vcgencmd >/dev/null 2>&1; then
    echo "## raspberry pi";        vcgencmd measure_temp; vcgencmd get_throttled; free -h
  fi
} > "$out" 2>&1
echo "saved $out"
grep -E "^OpenSSL|X25519MLKEM768|aarch64|x86_64" "$out" | head
