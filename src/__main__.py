import config as cfg
import os, time
from gpiozero import LED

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

if __name__ == "__main__":
    main()