import psutil

def get_RPI_temperature() -> dict[str, float]:
    try:
        temps = psutil.sensors_temperatures()
        return dict( (name, temp.current) for name, temp_list in temps.items() for temp in temp_list )
    except Exception as e:
        raise RuntimeError(f"Error reading Raspberry Pi temperature: {e}")