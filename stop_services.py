"""Stop all running services"""
import os, signal, subprocess

# Find and kill processes on ports 3000 and 8880
for port in [3000, 8880]:
    try:
        result = subprocess.run(
            f'netstat -ano | findstr :{port} | findstr LISTENING',
            shell=True, capture_output=True, text=True
        )
        for line in result.stdout.strip().split('\n'):
            if line:
                pid = line.strip().split()[-1]
                subprocess.run(f'taskkill /F /PID {pid}', shell=True)
                print(f'Stopped PID {pid} (port {port})')
    except:
        pass
print('Done')
