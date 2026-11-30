import os
from pathlib import Path

from pico2d import open_canvas, close_canvas
import game_framework

import menu_mode as start_mode  # [LEC19] 메뉴에서 시작한다.

def main():
    # Load game assets relative to this file, regardless of the launch directory.
    os.chdir(Path(__file__).resolve().parent)
    open_canvas(1280, 1024)
    try:
        game_framework.run(start_mode)
    finally:
        close_canvas()


if __name__ == '__main__':
    main()
