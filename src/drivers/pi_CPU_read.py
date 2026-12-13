from ast import Tuple

import psutil
import subprocess

def get_cpu_frequency() -> tuple[float, ...]:
    """Get the current CPU frequency in MHz."""
    try:
        freq = psutil.cpu_freq(percpu=True)
        if freq is not None:
            return tuple( f.current for f in freq )
        else:
            raise RuntimeError("Could not read CPU frequency.")
    except Exception as e:
        raise RuntimeError(f"Error reading CPU frequency: {e}")

def get_cpu_percentage() -> tuple[float, ...]:
    """Get the current CPU usage percentage."""
    try:
        return tuple( psutil.cpu_percent(interval=None, percpu=True) )
    except Exception as e:
        raise RuntimeError(f"Error reading CPU usage percentage: {e}")
