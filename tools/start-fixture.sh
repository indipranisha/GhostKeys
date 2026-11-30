#!/usr/bin/env bash
set -euo pipefail
sudo apt-get -o Acquire::Retries=3 update -qq
sudo apt-get -o Acquire::Retries=3 install -y openssh-server python3-tk
sudo useradd -m -s /bin/bash gk-fixture
printf '%s\n' 'gk-fixture:ephemeral-fixture-password' | sudo chpasswd
mkdir -p /tmp/gk-ssh
ssh-keygen -q -t ed25519 -N '' -f /tmp/gk-ssh/host
ssh-keygen -q -t ed25519 -N '' -f /tmp/gk-ssh/client
sudo install -d -m 700 -o gk-fixture -g gk-fixture /home/gk-fixture/.ssh
sudo install -m 600 -o gk-fixture -g gk-fixture /tmp/gk-ssh/client.pub /home/gk-fixture/.ssh/authorized_keys
ssh-keygen -p -P '' -N 'fixture-passphrase' -f /tmp/gk-ssh/client >/dev/null
mkdir -p app/src/androidTest/assets
cp /tmp/gk-ssh/client app/src/androidTest/assets/ssh-fixture-key
cat > /tmp/gk-ssh/sshd_config <<CONFIG
Port 2222
ListenAddress 127.0.0.1
HostKey /tmp/gk-ssh/host
PidFile /tmp/gk-ssh/sshd.pid
PasswordAuthentication yes
PubkeyAuthentication yes
UsePAM no
AllowTcpForwarding yes
PermitRootLogin no
AllowUsers gk-fixture
CONFIG
sudo mkdir -p /run/sshd
sudo /usr/sbin/sshd -f /tmp/gk-ssh/sshd_config -E /tmp/gk-ssh/sshd.log
sudo chmod 644 /tmp/gk-ssh/sshd.log
python3 tools/receiver_fixture.py > /tmp/gk-ssh/receiver.log 2>&1 &
