import subprocess
import psutil

def get_usage():
    result = subprocess.run(["powershell", "-Command", r'((((Get-Counter "\GPU Engine(*engtype_3D)\Utilization Percentage").CounterSamples) | where CookedValue).CookedValue | measure -sum).sum'], capture_output=True, text=True).stdout.strip()
    gpu = int(float(result))

    cpu = int(psutil.cpu_percent())

    ram = int(psutil.virtual_memory().percent)

    usage = {
        'cpu': cpu,   #percent
        'ram': ram,   #percent
        'gpu': gpu    #percent
    }

    return usage

