import config as cfg
import os, time
from gpiozero import LED
from drivers.pi_temp_read import get_RPI_temperature
from drivers.pi_CPU_read import get_cpu_frequency, get_cpu_percentage

def main(argv=None) -> None:
    print(cfg.detect_board())
    config = cfg.load_config()
    print(config)
    
    cnt = 0
    bin_cnt = [0,0,0]
    leds = [LED(config.leds[i]) for i in range(3)]
    while True:
        time.sleep(0.5)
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
        try:
            cpu_temp = get_RPI_temperature()
            print("TEMP ===")
            print(cpu_temp)
            cpu_freq = get_cpu_frequency()
            print("FREQ ===")
            print(cpu_freq)
            cpu_usage = get_cpu_percentage()
            print("USAGE ===")
            print(cpu_usage)
        except RuntimeError as e:
            print(e)

if __name__ == "__main__":
    main()