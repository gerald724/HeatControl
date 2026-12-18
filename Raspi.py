
from importlib.resources import path
from time import time, sleep

import paramiko

class Raspi:
    def __init__(self, ip, username, password, console_print=None):
        self.ip = ip
        self.username = username
        self.password = password
        self.host = 'geraldsraspi' if '40' in ip else 'HeatControl'
        self.ssh = paramiko.SSHClient()
        self.console_print = console_print
        self.ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
        self.cwd = "/mnt/HAB/dev2/HeatControl"
        self.process_id = None

    def connect(self):
        try:
            self.ssh.connect(self.ip, username=self.username, password=self.password)
            return True
        except Exception as e:
            if self.console_print is not None:
                self.console_print(f"Fehler bei der Verbindung zum Raspi: {e}")
            return False

    def execute_command(self, command):
        output = None
        self.con_print(f"{self.host}:{self.cwd}> {command}")
        stdin, stdout, stderr = self.ssh.exec_command(f'cd {self.cwd} && {command}')
        if not command.endswith('&'):  # Nur auf Ausgabe warten, wenn es kein Hintergrundprozess ist
            for line in stderr.read().decode().splitlines():
                self.con_print(line)
            output = stdout.read().decode().splitlines()
            for line in output:
                self.con_print(line)
        return output

    def start_HeatControl(self):
        self.execute_command(f'source heatenv/bin/activate && python -m HeatControl 1>>log/trace_{self.host}.log 2>>log/error_{self.host}.log &')
        return self.check_HeatControl()
    
    def stop_HeatControl(self):
        self.execute_command(f'kill -SIGINT {self.process_id}')
        count = 0
        while self.check_HeatControl() and count < 5:
            self.con_print("Warte auf Beendigung von HeatControl...")
            sleep(1)
            count += 1
        success = count < 5
        self.con_print(f"HeatControl wurde {'erfolgreich ' if success else 'nicht '}beendet.")
        return success
        
    def check_HeatControl(self):
        output = self.execute_command('ps -ef | grep HeatControl')
        if output is None:
            return False
        for line in output:
            if 'HeatControl' in line and 'python' in line and not 'bash -c cd ' in line:
                self.process_id = line.split()[1]  # PID ist die zweite Spalte
                return True
        self.process_id = None
        return False
    
    def close_connection(self):
        self.ssh.close()

    def con_print(self, msg):
        if self.console_print is not None:
            self.console_print(msg)

'''
r = Raspi('192.168.178.40', 'pi', 'Hgheko_66')

if not r.check_HeatControl():
    print("HeatControl läuft nicht, starte HeatControl...")
    if not r.start_HeatControl():
        raise Exception("HeatControl konnte nicht gestartet werden")
    print("HeatControl wurde erfolgreich gestartet.")
r.close_connection()
'''
