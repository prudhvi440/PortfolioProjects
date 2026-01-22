#!/usr/bin/env bash
set -euo pipefail

SSID="SmartFarm_Connect"
PASSPHRASE="smartfarm123"

sudo apt-get update
sudo apt-get install -y hostapd dnsmasq

sudo systemctl stop hostapd
sudo systemctl stop dnsmasq

sudo bash -c "cat > /etc/hostapd/hostapd.conf" <<CONFIG
interface=wlan0
ssid=${SSID}
hw_mode=g
channel=6
wmm_enabled=0
auth_algs=1
wpa=2
wpa_passphrase=${PASSPHRASE}
wpa_key_mgmt=WPA-PSK
rsn_pairwise=CCMP
CONFIG

sudo bash -c "cat > /etc/dnsmasq.conf" <<CONFIG
interface=wlan0
dhcp-range=192.168.50.2,192.168.50.100,255.255.255.0,24h
CONFIG

sudo sed -i 's|#DAEMON_CONF=""|DAEMON_CONF="/etc/hostapd/hostapd.conf"|' /etc/default/hostapd

sudo bash -c "cat >> /etc/dhcpcd.conf" <<CONFIG
interface wlan0
  static ip_address=192.168.50.1/24
  nohook wpa_supplicant
CONFIG

sudo systemctl unmask hostapd
sudo systemctl enable hostapd
sudo systemctl enable dnsmasq
sudo systemctl restart hostapd
sudo systemctl restart dnsmasq

echo "Hotspot ${SSID} configured. Reboot recommended."
