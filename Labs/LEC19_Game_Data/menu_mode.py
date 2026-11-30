import tomllib
from pathlib import Path

from pico2d import *
import game_framework
import game_world
import common
import play_mode
import save_data

from ground import Ground
from boy import Boy
from ball import Ball
from zombie import Zombie

menu = None
font = None
save_entries = None
selected = 0
message = ''
VISIBLE_SAVES = 10


def init():
    global menu, font
    menu = load_image('menu.png')
    font = load_font('ENCR10B.TTF', 20)
    resume()


def finish():
    global menu, font
    menu = font = None


def pause():
    pass


def resume():
    global save_entries, selected, message
    save_entries = None
    selected = 0
    message = ''


# [N] 새 게임: 게임 월드를 새로 만든다.
def create_new_world():
    with Path(__file__).with_name('zombie_data.toml').open('rb') as file:
        zombie_data = tomllib.load(file)['zombies']

    setup_world(Boy(), [Ball() for _ in range(30)], [Zombie(**data) for data in zombie_data])


def setup_world(boy, balls, zombies):
    game_world.add_object(Ground(), 0)

    # 소년과 좀비보다 먼저 공을 추가해 그들 아래에 그린다.
    game_world.add_objects(balls)

    common.boy = boy
    game_world.add_object(boy)
    game_world.add_collision_pair('boy:ball', boy, None)

    for zombie in zombies:
        game_world.add_object(zombie)
        game_world.add_collision_pair('zombie:ball', zombie, None)

    for ball in balls:
        game_world.add_collision_pair('boy:ball', None, ball)
        game_world.add_collision_pair('zombie:ball', None, ball)


def load_saved_world(path):
    global message
    try:
        boy, balls, zombies = save_data.load_world(path)
    except (OSError, ValueError):
        message = 'Could not load this save.'
        return

    setup_world(boy, balls, zombies)
    game_framework.push_mode(play_mode)


def handle_events():
    global save_entries, selected, message
    for event in get_events():
        if event.type == SDL_QUIT:
            game_framework.quit()
            return
        if event.type != SDL_KEYDOWN:
            continue

        if save_entries is not None:
            if event.key == SDLK_ESCAPE:
                resume()
                return
            if save_entries and event.key in (SDLK_UP, SDLK_DOWN):
                step = -1 if event.key == SDLK_UP else 1
                selected = clamp(0, selected + step, len(save_entries) - 1)
                message = ''
            elif save_entries and event.key in (SDLK_RETURN, SDLK_KP_ENTER):
                load_saved_world(save_entries[selected])
                return
        elif event.key == SDLK_ESCAPE:
            game_framework.quit()
            return
        elif event.key == SDLK_n:
            create_new_world()
            game_framework.push_mode(play_mode)
            return
        elif event.key == SDLK_l:
            save_entries = save_data.list_saves()
            selected = 0


def update():
    pass


def render():
    clear_canvas()
    center_x, center_y = get_canvas_width() // 2, get_canvas_height() // 2
    if save_entries is None:
        menu.draw(center_x, center_y)
        font.draw(center_x - 200, center_y - 115, 'ESC: Quit', (255, 255, 255))
    else:
        render_save_history(center_x - 200, center_y + 180)
    update_canvas()


def render_save_history(x, y):
    font.draw(x, y, 'SAVE HISTORY', (255, 255, 255))
    controls = 'UP/DOWN: Select    ENTER: Load    ESC: Back' if save_entries else 'ESC: Back'
    font.draw(x, y - 35, controls, (200, 200, 200))

    if not save_entries:
        font.draw(x, y - 90, 'No saved games. Press S while playing to save.', (255, 255, 255))
        return

    first = (selected // VISIBLE_SAVES) * VISIBLE_SAVES
    for index, path in enumerate(save_entries[first:first + VISIBLE_SAVES], start=first):
        marker = '> ' if index == selected else '  '
        color = (255, 215, 70) if index == selected else (255, 255, 255)
        label = f'{marker}{index + 1}. {save_data.save_label(path)}'
        font.draw(x, y - 85 - (index - first) * 30, label, color)

    font.draw(x, y - 390, f'{selected + 1} / {len(save_entries)}', (200, 200, 200))
    if message:
        font.draw(x, y - 420, message, (255, 130, 130))
