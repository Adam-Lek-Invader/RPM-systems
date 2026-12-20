from src import config as cfg
import os, time
from gpiozero import LED
from src.drivers.pi_temp_read import get_RPI_temperature
from src.drivers.pi_CPU_read import get_cpu_frequency, get_cpu_percentage

config = cfg.load_config()
leds = [LED(config.leds[i]) for i in range(3)]

def main(argv=None) -> None:
    print(cfg.detect_board())
    config = cfg.load_config()
    print(config)
    
    cnt = 0
    bin_cnt = [0,0,0]
    leds = [LED(config.leds[i]) for i in range(3)]
    while True:
        time.sleep(2)
        cnt += 1
        bin_cnt[2] = cnt % 2
        bin_cnt[1] = (cnt // 2) % 2
        bin_cnt[0] = (cnt // 4) % 2
        for i in range(3):
            if bin_cnt[i]:
                leds[i].on()
            else:
                leds[i].off()

        # get RPI stats
        cpu_temp = get_RPI_temperature()
        print("TEMP ===")
        print(cpu_temp)
        cpu_freq = get_cpu_frequency()
        print("FREQ ===")
        print(cpu_freq)
        cpu_usage = get_cpu_percentage()
        print("USAGE ===")
        print(cpu_usage)

async def write_diodes(cnt:int) -> str:
    """Write the binary representation of cnt to the 3 LEDs."""
    bin_cnt = [0,0,0]
    bin_cnt[2] = cnt % 2
    bin_cnt[1] = (cnt // 2) % 2
    bin_cnt[0] = (cnt // 4) % 2
    for i in range(3):
        if bin_cnt[i]:
            leds[i].on()
        else:
            leds[i].off()
    return f"Set LEDs to {cnt} (binary {bin_cnt[0]}{bin_cnt[1]}{bin_cnt[2]})"

def get_stats()->list[dict[str, str]]:
    cpu_temp = get_RPI_temperature()
    cpu_freq = get_cpu_frequency()
    cpu_usage = get_cpu_percentage()
    return [
        {"label": "CPU Temperature", "value": f"{cpu_temp[list(cpu_temp.keys())[0]]:.2f}", "unit": "°C"},
        {"label": "CPU Frequency", "value": f"{cpu_freq[0]:.2f}", "unit": "MHz"},
        *[  #unpach
            {"label": f"CPU Usage {i}", "value": f"{cpu_usage[i]:.2f}", "unit": "%"}
            for i in range(4)
        ],
    ]

if __name__ == "__main__":
    main()