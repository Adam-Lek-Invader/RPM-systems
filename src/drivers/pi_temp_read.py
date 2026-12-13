import psutil
from pyparsing import Dict

def get_RPI_temperature() -> Dict[str, float]:
    try:
        temps = psutil.sensors_temperatures()
        return temps
    except Exception as e:
        raise RuntimeError(f"Error reading Raspberry Pi temperature: {e}")