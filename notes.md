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