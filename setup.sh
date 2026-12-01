#!/usr/bin/env bash
set -euo pipefail

project_name="SSH HID Keyboard"
mode="${1:---install}"
python_runtime="${SSH_HID_KEYBOARD_PYTHON:-${LAN_KEYBOARD_PYTHON:-python3}}"
if [[ "$mode" != "--install" && "$mode" != "--check" ]]; then
  echo "Usage: $0 [--install|--check]" >&2
  exit 64
fi
if [[ "$(uname -s)" != "Linux" ]]; then
  echo "$project_name Linux setup only runs on Linux." >&2
  exit 1
fi
if ! command -v apt-get >/dev/null 2>&1; then
  echo "This setup currently supports Debian and Ubuntu systems that use apt." >&2
  exit 1
fi

script_dir="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
requirements_file="$script_dir/requirements-linux.txt"
if [[ ! -r "$requirements_file" ]]; then
  echo "Missing $requirements_file" >&2
  exit 1
fi

if [[ "$(id -u)" -eq 0 ]]; then
  sudo_cmd=()
else
  if ! command -v sudo >/dev/null 2>&1; then
    echo "sudo is required to install system packages." >&2
    exit 1
  fi
  sudo_cmd=(sudo)
fi

section() { printf '\n%s\n' "== $1 =="; }
have_default_route() { ip route show default 2>/dev/null | grep -q '^default'; }
have_https() { curl -fsSIL --connect-timeout 5 --max-time 10 https://deb.debian.org/ >/dev/null 2>&1; }

section "System"
if [[ -r /etc/os-release ]]; then
  . /etc/os-release
  echo "OS: ${PRETTY_NAME:-unknown}"
else
  echo "OS: unknown"
fi
echo "Kernel: $(uname -r)"
echo "Architecture: $(uname -m)"

section "Detected network hardware"
if command -v lspci >/dev/null 2>&1; then
  lspci -nnk | awk '
    /^[0-9a-fA-F].*(Ethernet controller|Network controller|Wireless controller)/ {show=1}
    show {print}
    show && /^[^[:space:]]/ && $0 !~ /(Ethernet controller|Network controller|Wireless controller)/ {show=0}
  ' || true
else
  echo "PCI inventory will be available after pciutils is installed."
fi
if command -v lsusb >/dev/null 2>&1; then
  lsusb || true
else
  echo "USB inventory will be available after usbutils is installed."
fi
if command -v ip >/dev/null 2>&1; then
  echo
  ip -brief link || true
fi

if [[ "$mode" == "--check" ]]; then
  section "Dependency check"
  failed=0
  for command_name in "$python_runtime" ssh ip; do
    if command -v "$command_name" >/dev/null 2>&1; then
      echo "PASS: $command_name"
    else
      echo "FAIL: $command_name is missing"
      failed=1
    fi
  done
  if "$python_runtime" -c 'import sys, tkinter, venv; assert sys.version_info >= (3, 11)' >/dev/null 2>&1; then
    echo "PASS: Python 3.11+, Tk and venv"
  else
    echo "FAIL: Python 3.11+, Tk or venv"
    failed=1
  fi
  if have_default_route; then echo "PASS: default route"; else echo "FAIL: no default route"; failed=1; fi
  if getent hosts deb.debian.org >/dev/null 2>&1; then echo "PASS: DNS"; else echo "FAIL: DNS"; failed=1; fi
  if have_https; then echo "PASS: HTTPS package access"; else echo "FAIL: HTTPS package access"; failed=1; fi
  if command -v lspci >/dev/null 2>&1 && lspci -nn -d 14e4:43a0 | grep -q .; then
    wlan_driver="$(lspci -nnk -d 14e4:43a0 | awk -F ': ' '/Kernel driver in use:/ {print $2; exit}')"
    if [[ "$wlan_driver" == wl ]] && nmcli -t -f TYPE device status | grep -qx wifi; then
      echo "PASS: BCM4360 uses wl and a Wi-Fi interface exists"
    else
      echo "FAIL: BCM4360 uses ${wlan_driver:-no driver}; expected wl and a Wi-Fi interface"
      failed=1
    fi
  fi
  exit "$failed"
fi

section "Network prerequisite"
if ! command -v ip >/dev/null 2>&1 || ! have_default_route; then
  cat >&2 <<'EOF'
No working network route is available. Driver packages cannot be downloaded yet.
Connect temporary USB phone tethering, a USB/Thunderbolt Ethernet adapter, or a
Linux-compatible USB Wi-Fi adapter, then run setup.sh again.
EOF
  exit 2
fi
if ! getent hosts deb.debian.org >/dev/null 2>&1; then
  echo "DNS is not working. Fix the temporary connection, then run setup.sh again." >&2
  exit 2
fi

section "Base dependencies"
mapfile -t base_packages < <(sed -E '/^[[:space:]]*(#|$)/d' "$requirements_file")
"${sudo_cmd[@]}" apt-get update
"${sudo_cmd[@]}" apt-get install -y "${base_packages[@]}"

pci_inventory="$(lspci -nn 2>/dev/null || true)"
usb_inventory="$(lsusb 2>/dev/null || true)"
hardware_inventory="$pci_inventory"$'\n'"$usb_inventory"
driver_packages=()

if grep -Eqi 'Broadcom.*(BCM4360|\[14e4:(43a0|4360)\])' <<<"$hardware_inventory"; then
  driver_packages+=(broadcom-sta-dkms dkms "linux-headers-$(uname -r)")
elif grep -Eqi 'Broadcom' <<<"$hardware_inventory"; then
  driver_packages+=(firmware-brcm80211)
fi
grep -Eqi 'Intel Corporation.*(Wireless|Wi-Fi|WLAN)' <<<"$hardware_inventory" && driver_packages+=(firmware-iwlwifi)
grep -Eqi '(Realtek|\[10ec:)' <<<"$hardware_inventory" && driver_packages+=(firmware-realtek)
grep -Eqi '(Atheros|Qualcomm.*(Wireless|Network)|\[168c:)' <<<"$hardware_inventory" && driver_packages+=(firmware-atheros)

if ((${#driver_packages[@]})); then
  section "Detected network driver packages"
  printf '%s\n' "${driver_packages[@]}"
  # `apt-cache show` can find metadata even when apt has no installable
  # candidate. Check the candidate explicitly before adding Debian components.
  missing_components=()
  for package in "${driver_packages[@]}"; do
    candidate="$(apt-cache policy "$package" | awk '/^[[:space:]]*Candidate:/ {print $2; exit}')"
    if [[ -z "$candidate" || "$candidate" == "(none)" ]]; then
      case "$package" in
        broadcom-sta-dkms) missing_components+=(non-free) ;;
        firmware-*) missing_components+=(non-free-firmware) ;;
      esac
    fi
  done
  if [[ "${ID:-}" == "debian" && ${#missing_components[@]} -gt 0 ]]; then
    codename="${VERSION_CODENAME:-trixie}"
    repo_file="/etc/apt/sources.list.d/ssh-hid-keyboard-drivers.sources"
    mapfile -t missing_components < <(printf '%s\n' "${missing_components[@]}" | sort -u)
    printf 'Types: deb\nURIs: https://deb.debian.org/debian\nSuites: %s %s-updates\nComponents: %s\nSigned-By: /usr/share/keyrings/debian-archive-keyring.gpg\n' "$codename" "$codename" "${missing_components[*]}" | "${sudo_cmd[@]}" tee "$repo_file" >/dev/null
    "${sudo_cmd[@]}" apt-get update
  fi
  for package in "${driver_packages[@]}"; do
    candidate="$(apt-cache policy "$package" | awk '/^[[:space:]]*Candidate:/ {print $2; exit}')"
    if [[ -z "$candidate" || "$candidate" == "(none)" ]]; then
      echo "No installation candidate for $package. Check Debian package sources and network access." >&2
      exit 1
    fi
  done
  "${sudo_cmd[@]}" apt-get install -y "${driver_packages[@]}"
  if printf '%s\n' "${driver_packages[@]}" | grep -qx broadcom-sta-dkms; then
    if ! "${sudo_cmd[@]}" modprobe wl; then
      echo "The wl module could not load in this session; reboot with temporary networking attached and check again." >&2
    fi
  fi
else
  section "Network drivers"
  echo "No additional firmware package was selected from known PCI/USB vendor IDs."
  echo "Existing in-kernel drivers will be used."
fi

"${sudo_cmd[@]}" rfkill unblock all || true
"${sudo_cmd[@]}" systemctl enable --now NetworkManager

section "Validation"
failure=0
"$python_runtime" -c 'import sys, tkinter, venv; assert sys.version_info >= (3, 11)' && echo "PASS: Python, Tk and venv" || failure=1
ssh -V 2>&1 | head -n 1
ip -brief link
missing_pci_drivers="$(lspci -nnk | awk '
  /^[0-9a-fA-F]/ {
    if (network && !driver) print device
    network = ($0 ~ /(Ethernet controller|Network controller|Wireless controller)/)
    device = $0
    driver = 0
    next
  }
  network && /Kernel driver in use:/ {driver=1}
  END {if (network && !driver) print device}
')"
if [[ -n "$missing_pci_drivers" ]]; then
  echo "FAIL: network hardware without an active kernel driver:"
  echo "$missing_pci_drivers"
  failure=1
else
  echo "PASS: detected PCI network hardware has an active kernel driver"
fi
if have_default_route; then echo "PASS: default route"; else echo "WARN: no default route"; failure=1; fi
if getent hosts github.com >/dev/null 2>&1; then echo "PASS: DNS"; else echo "FAIL: DNS"; failure=1; fi
if curl -fsSIL --connect-timeout 5 --max-time 10 https://github.com/ >/dev/null; then echo "PASS: HTTPS to GitHub"; else echo "FAIL: HTTPS to GitHub"; failure=1; fi
if [[ -n "${DISPLAY:-}${WAYLAND_DISPLAY:-}" ]]; then echo "PASS: graphical session"; else echo "WARN: no graphical session detected in this shell"; fi
if lspci -nn -d 14e4:43a0 | grep -q .; then
  wlan_driver="$(lspci -nnk -d 14e4:43a0 | awk -F ': ' '/Kernel driver in use:/ {print $2; exit}')"
  if [[ "$wlan_driver" == wl ]] && nmcli -t -f TYPE device status | grep -qx wifi; then
    echo "PASS: BCM4360 uses wl and a Wi-Fi interface exists"
  else
    echo "WARN: BCM4360 uses ${wlan_driver:-no driver}; reboot, then run setup.sh --check"
  fi
fi

if ((failure)); then
  echo "$project_name prerequisites are incomplete; review the failures above." >&2
  exit 1
fi
echo "$project_name prerequisites are ready."

