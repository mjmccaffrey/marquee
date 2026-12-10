"""Marquee Lighted Sign Project - column game"""

# No docstrings.
# self.player.events....

from enum import auto, StrEnum
from dataclasses import dataclass, field
import itertools
import logging
from typing import ClassVar
from typing_extensions import override

from ..abstract.gamemode import BoardTemplate, Character, GameMode, Square
from devices.color import Colors, RGB
from schemas import button_to_column, column_buttons, ButtonName, ControlName

log = logging.getLogger('marquee.' + __name__)


board_template: BoardTemplate = {
    0: Square(down=12),
    1: Square(down=13),
    2: Square(down=14),
    3: Square(down=4),
    4: Square(down=5),
    5: Square(),
    6: Square(),
    7: Square(),
    8: Square(),
    9: Square(),
    10: Square(down=9),
    11: Square(down=10),
}
board_entry_points = [11, 0, 1, 2, 3]


class Event(StrEnum):
    """Events / messages."""
    TARGET_HIT = auto()
    TARGET_ESCAPED = auto()


# class Sound(StrEnum):
#     BARON_ROAR = 'dsbrssit.wav'

class Target(Character):
    column: int
    coord: int = field(init=False)

    symbol: str = '*'
    color: ClassVar[Color] = RGB(255, 176, 124)
    brightness: int = 50
    draw_priority: int = 1

    def __post_init__(self):
        self.game.register_entity(self)
        self.coord = board_entry_points[self.column]
        self.game.place_entity(self, self.coord)

    @override
    def execute(self) -> None:
        new_coord = self.game.board_template[self.coord].down
        if new_coord is None:
            self.effect_escape()
        else:
            self.game.move_character(self, new_coord)

    def respond_to_shot(self, column: int) -> bool:
        if column == self.column:
            self.effect_hit()
            return True
        return False

    def effect_hit(self):
        self.game.player.events.notify(Event.TARGET_HIT)
        self.game.delete_entity(self)

    def effect_escape(self):
        self.game.player.events.notify(Event.TARGET_ESCAPED)
        self.game.delete_entity(self)
    

@dataclass(kw_only=True)
class ColumnGame(GameMode):
    """"""

    def __post_init__(self):
        """Initialize board."""
        super().__post_init__()
        assert self.lights.gamut is not None  # Lights are color.
        RGB.adjust_incomplete_colors(self.lights.gamut)
        # self.init_sound()
        self.lights.set_channels(on=False)
        self.player.events.subscribe(Event.TARGET_ESCAPED, self.target_escaped)
        self.player.events.subscribe(Event.TARGET_HIT, self.target_hit)
        self.target_serial = itertools.count()
        self.active = False


    # def init_sound(self):
    #     """Load sounds."""
    #     self.sounds = {
    #         sound: pygame.mixer.Sound(f'modes/pacman/pacman_{sound}.wav')
    #         for sound in Sound
    #     }

    # def play_sound(self, sound: Sound):
    #     """Play sound."""
    #     self.sounds[sound].play()


    def start_music(self):
        """"""
        # pygame.mixer.music.play(-1)

    @override
    def control_action(self, control: ControlName) -> bool:
        """Respond to control action and return True if handled."""
        match control:
            case button if button in column_buttons:
                if not self.active:
                    self.active = True
                self.fire_at_targets(button_to_column[ButtonName(control)])
                return True
            case _:
                return False

    def fire_at_targets(self, column: int) -> bool:
        for target in self.characters_by_name.values():
            assert isinstance(target, Target)
            if target.respond_to_shot(column):
                return True
        return False
    
    def target_escaped(self) -> None:
        self.player.events.notify(Event.TARGET_ESCAPED)
        if self.active:
            self.active = False

    def target_hit(self) -> None:
        self.player.events.notify(Event.TARGET_HIT)
        pass

