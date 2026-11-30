from time import monotonic

from pico2d import *
import game_world
import game_framework
import common
import save_data


font = None
message = ''
message_until = 0.0


def handle_events():
    global message, message_until
    for event in get_events():
        if event.type == SDL_QUIT:
            game_framework.quit()
            return
        elif event.type == SDL_KEYDOWN and event.key == SDLK_ESCAPE:
            game_framework.pop_mode()
            return
        elif event.type == SDL_KEYDOWN and event.key == SDLK_s:
            try:
                path = save_data.save_world()
                message = f'Saved: {save_data.save_label(path)}'
            except OSError:
                message = 'Could not save this game.'
            message_until = monotonic() + 3.0
        else:
            common.boy.handle_event(event)


def init():
    global font, message_until
    font = load_font('ENCR10B.TTF', 18)
    message_until = 0.0


def pause():
    common.boy.pause()


def resume():
    pass


def finish():
    global font
    font = None
    game_world.clear()
    common.boy = None


def update():
    game_world.update()
    game_world.handle_collisions()  # 모든 객체를 움직인 다음 충돌을 검사한다.


def render():
    clear_canvas()
    game_world.render()
    status = message if monotonic() < message_until else 'S: Save    ESC: Menu'
    font.draw(17, get_canvas_height() - 23, status, (0, 0, 0))
    font.draw(16, get_canvas_height() - 22, status, (255, 255, 255))
    update_canvas()
