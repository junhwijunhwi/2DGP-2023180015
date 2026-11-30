from datetime import datetime
from pathlib import Path
import pickle
from tempfile import NamedTemporaryFile

from ball import Ball
from boy import Boy
import common
import game_world
from zombie import Zombie


SAVE_DIR = Path(__file__).resolve().with_name('saves')
SAVE_VERSION = 2
SAVE_CLASSES = {(cls.__module__, cls.__name__): cls for cls in (Boy, Ball, Zombie)}


class SaveFormatError(ValueError):
    pass


class SaveUnpickler(pickle.Unpickler):
    def find_class(self, module, name):
        try:
            return SAVE_CLASSES[module, name]
        except KeyError:
            raise pickle.UnpicklingError('Unexpected class in save file') from None


def save_world():
    objects = game_world.world[1]
    state = {
        'version': SAVE_VERSION,
        'boy': common.boy,
        'balls': [ball for ball in objects if isinstance(ball, Ball)],
        'zombies': [zombie for zombie in objects if isinstance(zombie, Zombie)],
    }

    SAVE_DIR.mkdir(exist_ok=True)
    path = SAVE_DIR / datetime.now().strftime('%Y-%m-%d %H-%M-%S.%f.pkl')
    temporary = None
    try:
        with NamedTemporaryFile(dir=SAVE_DIR, suffix='.tmp', delete=False) as file:
            temporary = Path(file.name)
            pickle.dump(state, file, protocol=pickle.HIGHEST_PROTOCOL)
        temporary.replace(path)
    finally:
        if temporary is not None:
            temporary.unlink(missing_ok=True)
    return path


def list_saves():
    return sorted(SAVE_DIR.glob('*.pkl'), reverse=True)


def save_label(path):
    date, _, time = path.stem.partition(' ')
    return f'{date} {time.replace("-", ":")}' if time else date


def restore_legacy_object(cls, state):
    obj = cls.__new__(cls)
    obj.__setstate__(state)
    return obj


def load_world(path):
    try:
        with path.open('rb') as file:
            state = SaveUnpickler(file).load()
        version = state['version']
        boy, balls, zombies = state['boy'], state['balls'], state['zombies']
        if version == 1:
            # 이전 저장 파일의 상태 데이터도 같은 복원 메서드에 전달한다.
            boy = restore_legacy_object(Boy, boy)
            balls = [restore_legacy_object(Ball, state) for state in balls]
            zombies = [restore_legacy_object(Zombie, state) for state in zombies]
        elif version != SAVE_VERSION:
            raise SaveFormatError('Unsupported save version')

        if not (
            isinstance(boy, Boy)
            and isinstance(balls, list) and all(isinstance(ball, Ball) for ball in balls)
            and isinstance(zombies, list) and all(isinstance(zombie, Zombie) for zombie in zombies)
        ):
            raise SaveFormatError('Invalid world in save file')
    except (pickle.UnpicklingError, EOFError, KeyError, TypeError, OverflowError) as exc:
        raise SaveFormatError('Invalid save data') from exc

    return boy, balls, zombies
