import subprocess
import psutil
import HardView

def get_usage():
    result = subprocess.run(["powershell", "-Command", r'((((Get-Counter "\GPU Engine(*engtype_3D)\Utilization Percentage").CounterSamples) | where CookedValue).CookedValue | measure -sum).sum'],
                            capture_output=True, text=True, creationflags=subprocess.CREATE_NO_WINDOW).stdout.strip()
    gpu = round(float(result), 1)

    cpu = round(psutil.cpu_percent(), 1)

    obj = HardView.LiveView.PyTempCpu()
    obj.update()
    cpu_temp = obj.get_temp()

    mem = psutil.virtual_memory()
    ram = round(mem.percent, 1)
    ram_ = f"{round(mem.used / 1024 **3, 1)} GB / {round(mem.total / 1024 **3)} GB"

    usage = {
        'cpu': cpu,              #percent
        'cpu_temp': cpu_temp,    #°C
        'ram': ram,              #percent
        'ram_': ram_,            #GB
        'gpu': gpu               #percent
    }

    return usage

