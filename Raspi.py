
import paramiko

class Raspi:
    def __init__(self, ip, username, password):
        self.ip = ip
        self.username = username
        self.password = password
        self.ssh = paramiko.SSHClient()
        self.ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
        self.ssh.connect(self.ip, username=self.username, password=self.password)

    def start_HeatControl(self):
        stdin, stdout, stderr = self.ssh.exec_command('/mnt/HAB/dev/HeatControl')
        stdin, stdout, stderr = self.ssh.exec_command('./watchdog.sh')
        output = stdout.read().decode().splitlines()
        errors = stderr.read().decode().splitlines()
        for line in output:
            if 'HeatControl läuft' in line or ' HeatControlgestartet' not in line:
                return True
        return False
    
    def check_HeatControl(self):
        stdin, stdout, stderr = self.ssh.exec_command('ps -ef | grep HeatControl.py')
        output = stdout.read().decode().splitlines()
        errors = stderr.read().decode().splitlines()
        for line in output:
            if 'HeatControl.py' in line and 'grep' not in line:
                return True
        return False
    
    def close_connection(self):
        self.ssh.close()

r = Raspi('192.168.178.40', 'pi', 'Hgheko_66')

if not r.check_HeatControl():
    print("HeatControl läuft nicht, starte HeatControl...")
    if not r.start_HeatControl():
        raise Exception("HeatControl konnte nicht gestartet werden")
    print("HeatControl wurde erfolgreich gestartet.")
r.close_connection()
