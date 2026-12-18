Todos
==========
- git repo konfigurieren
- paramico einrichten
import paramiko

ssh = paramiko.SSHClient()
ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
ssh.connect('hostname', username='user', password='pass')

stdin, stdout, stderr = ssh.exec_command('ls -la')
output = stdout.read().decode()
errors = stderr.read().decode()

ssh.close()

Loggen in MariaDB wiederbeleben
Grafiken für Kurvenverläufe der letzten X Tage
mit Paramico den Status von HeatControl ermitteln und restart ermöglichen


erledigt:
- GUI für HeatControlParams.yml schreiben


Start HeatControl:
sudo mount -t nfs //KleinNAS:/volume2/HAB /mnt/HAB
sudo mount -t nfs 192.168.178.34:/volume2/HAB /mnt/HAB
cd /mnt/HAB/dev/HeatControl
./watchdog.sh



Best practice on Raspberry Pi is: mount via fstab with systemd network-aware options, not by running a one-off command at boot.

Make sure NFS client tools are installed
sudo apt update
sudo apt install -y nfs-common

Make sure mountpoint exists
sudo mkdir -p /mnt/HAB

Add this line to fstab
192.168.178.34:/volume2/HAB /mnt/HAB nfs defaults,_netdev,nofail,x-systemd.automount,x-systemd.requires=network-online.target,x-systemd.after=network-online.target,timeo=14,retrans=3 0 0

Apply and test without reboot
sudo systemctl daemon-reload
sudo mount -a
findmnt /mnt/HAB
ls /mnt/HAB

Why this is reliable:

_netdev: marks it as network-dependent
x-systemd.requires/after=network-online.target: waits for network readiness
x-systemd.automount: creates an automount unit, so if network is late at boot, access to /mnt/HAB triggers mount when available
nofail: boot continues even if NAS is temporarily unavailable
Optional:
If your NAS requires NFSv4, add nfsvers=4.1 to the options list.



** SSH Access Best Practice **

Use SSH keys (public key auth). One-time setup:

Generate a key on your client machine:
ssh-keygen -t ed25519
Copy the public key to the Pi (enter password once):
type .ssh\id_ed25519.pub | ssh pi@192.168.178.38 "mkdir -p ~/.ssh; chmod 700 ~/.ssh; cat >> ~/.ssh/authorized_keys; chmod 600 ~/.ssh/authorized_keys"
Test login:
ssh pi@192.168.178.38
If configured correctly, no password prompt appears (unless you set a key passphrase).

Optional hardening (after key login works):

On the Pi, edit sshd config and set:
PubkeyAuthentication yes
PasswordAuthentication no
Restart SSH:
sudo systemctl restart sshd