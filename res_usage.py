import subprocess
import psutil

def get_usage():
    usage = {
        'cpu': 0,   #percent
        'ram': 0,   #KB
        'gpu': 0    #percent
    }

    return usage

