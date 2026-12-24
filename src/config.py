import tomllib, os
from pathlib import Path
from dataclasses import dataclass

MODEL_PATH = Path("/proc/device-tree/model") #path to the file that contains the model of the Raspberry Pi board

@dataclass(frozen=True)
class Config:
    board: str
    #i2c_bus: int
    #spi_bus: int
    #spi_device: int
    #spi_speed_hz: int
    #cam_size: tuple[int, int]
    #cam_fps: int
    camera_encoder: str
    leds: tuple[int, int, int]

def detect_board(model_path: Path = MODEL_PATH) -> str:
    if not model_path.exists():
        return "dev"  # not a Pi (your PC)

    model = model_path.read_text(errors="ignore")
    if "Raspberry Pi 5" in model:
        return "pi5"
    if "Zero 2" in model:
        return "zero2w"
    if "Raspberry Pi 4 Model B" in model:
        return "pi4B"

    raise RuntimeError(f"Unsupported board: {model!r}")


def load_config() -> Config:
    board = detect_board()
    try:
        text = Path(f"src/boards/{board}.toml").read_text()
    except FileNotFoundError:
        raise RuntimeError(f"No config file for board {board!r}") from None
    d = tomllib.loads(text)
    return Config(
        board=board,
        camera_encoder=d["CameraEncoder"]["encoder"],
        leds=tuple( [d["3LEDS"][f"led{i}"] for i in range(3)] )
    )