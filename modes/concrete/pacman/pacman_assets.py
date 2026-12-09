"""Marquee Lighted Sign Project - pac_man entities"""

from abc import ABC
from dataclasses import dataclass
from enum import auto, StrEnum
import logging
from typing import ClassVar
from typing_extensions import override

from devices.color import Color, Colors, RGB
from devices.joystick import Joystick
from ...abstract.gamemode import (
    Character, Entity, GameMode, BoardTemplate, Square, SpecialRender,
)

log = logging.getLogger('marquee.' + __name__)


@dataclass(kw_only=True, repr=False, eq=True)
class Dot(Entity):
    game: GameMode
    symbol: str = '*'
    color: ClassVar[Color] = RGB(255, 176, 124)
    brightness: int = 50
    draw_priority: int = 1

    def bitten(self):
        """Change state accordingly of bitten dot."""
        self.symbol = '.'
        self.brightness -= 40

    @property
    def consumed(self):
        """Has the dot been completely eaten?"""
        return self.brightness <= 0


@dataclass(kw_only=True, repr=False, eq=True)
class Fruit(Entity):
    game: GameMode
    symbol: str = 'O'
    color: RGB
    name: str = "Fruit"
    brightness: int = 80
    draw_priority: int = 2


@dataclass(kw_only=True, repr=False)
class PacMan(Character):
    game: GameMode
    symbol: str = '<'
    bite_event: str
    joystick: Joystick
    name: str = "PacMan"
    color: ClassVar[Color] = RGB(252, 234, 63)
    brightness: int = 80
    draw_priority: ClassVar[int] = 4
    turn_priority: ClassVar[int] = 1

    def next_coord(self):
        """Next square, based on joystick and board."""
        dir = self.joystick.direction
        if dir is None:
            return
        assert self.coord is not None
        return getattr(self.game.board[self.coord], dir, None)

    @override
    def execute(self):
        """Take turn."""
        coord = self.next_coord()
        if coord is not None:
            self.game.move_character(self, coord)
            edible = {e for e in self.game.board[coord] if e in {Dot, Fruit}}
            for e in edible:
                self.game.player.events.notify(self.bite_event, etype=e, coord=coord)


class Sound(StrEnum):
    BEGINNING = auto()
    CHOMP = auto()
    DEATH = auto()
    EATDOT = auto()
    EATFRUIT = auto()
    EATGHOST = auto()
    EXTRAPAC = auto()
    INTERMISSION = auto()
    SIREN = auto()


class GhostState(StrEnum):
    WAITING = auto()
    EMERGING = auto()
    CHASING = auto()


@dataclass(kw_only=True, repr=False)
class Ghost(Character, ABC):
    state_event: str
    brightness: int = 80
    draw_priority: ClassVar[int] = 3
    turn_priority: ClassVar[int] = 2
    wait_ticks: int
    emerge_ticks: int
    direction: int

    def __post_init__(self):
        """Initialize states."""
        self.change_state(GhostState.WAITING)

    def change_state(self, state: GhostState) -> None:
        """"""
        self.state = state
        self.game.player.events.notify(self.state_event, ghost=self, state=state)

    def waiting(self) -> None:
        """Waiting to enter emerge."""
        if self.game.tick + 1 == self.wait_ticks:
            self.change_state(GhostState.EMERGING)

    def emerging(self) -> None:
        """Entering board after short delay and 
           as soon as top 2 rows
           do not have PacMan or another Ghost."""
        if self.game.tick < self.emerge_ticks:
            return
        assert self.coord is None
        if not any(
            issubclass(e, Character)
            for s in [11, 0, 1, 2, 3]
            for e in self.game.board[s]
        ):
            self.game.place_entity(self, 1)
            self.change_state(GhostState.CHASING)

    def chasing(self) -> None:
        """In board and chasing PacMan."""
        if self.game.tick % 2:
            return
        assert self.coord is not None
        coord = (self.coord + self.direction) % len(base_board)
        self.game.move_character(self, coord)

    @override
    def execute(self) -> None:
        """Take turn."""
        match self.state:
            case GhostState.WAITING:
                self.waiting()
            case GhostState.EMERGING:
                self.emerging()
            case GhostState.CHASING:
                self.chasing()


@dataclass(kw_only=True, repr=False)
class Blinky(Ghost):
    name: str = "Blinky"
    symbol: str = 'B'
    color: ClassVar[Color] = Colors.RED


@dataclass(kw_only=True, repr=False)
class Pinky(Ghost):
    name: str = "Pinky"
    symbol: str = 'P'
    color: ClassVar[Color] = Colors.MAGENTA


@dataclass(kw_only=True, repr=False)
class Inky(Ghost):
    name: str = "Inky"
    symbol: str = 'I'
    color: ClassVar[Color] = Colors.TEAL


@dataclass(kw_only=True, repr=False)
class Clyde(Ghost):
    name: str = "Clyde"
    symbol: str = 'C'
    color: ClassVar[Color] = Colors.ORANGE


render_ghost_and_ghost = SpecialRender(
    name="GhostAndGhost",
    symbol='G',
    color=Colors.BLUE,
)
render_pacman_and_ghost = SpecialRender(
    name="PacManAndGhost",
    symbol='X',
    color=Colors.RED,
)


base_board: BoardTemplate = {
    0: Square(
        right=1, upright=1, downright=1,
        left=11, down=11, downleft=11,
        up=None, upleft=None,
    ),
    1: Square(
        left=0, downleft=0, upleft=0,
        right=2, downright=2, upright=2,
        up=None, down=None,
    ),
    2: Square(
        left=1, upleft=1, downleft=1,
        right=3, down=3, downright=3,
        up=None, upright=None,
    ),
    3: Square(
        down=4, downright=4, downleft=4,
        left=2, up=2, upleft=2,
        right=None, upright=None,
    ),       
    4: Square(
        up=3, upleft=3, upright=3,
        down=5, downleft=5, downright=5,
        left=None, right=None,
    ),
    5: Square(
        up=4, upleft=4, upright=4,
        left=6, down=6, downleft=6,
        right=None, downright=None,
    ),
    6: Square(
        left=7, downleft=7, upleft=7,
        up=5, right=5, upright=5,
        down=None, downright=None,
    ),
    7: Square(
        left=8, upleft=8, downleft=8,
        right=6, upright=6, downright=6,
        up=None, down=None,
    ),
    8: Square(
        right=7, downright=7, upright=7,
        up=9, left=9, upleft=9, 
        down=None, downleft=None,
    ),
    9: Square(
        up=10, upright=10, upleft=10,
        right=8, down=8, downright=8,
        left=None, downleft=None,
    ),
    10: Square(
        down=9, downleft=9, downright=9,
        up=11, upleft=11, upright=11,
        left=None, right=None,
    ),
    11: Square(
        down=10, downleft=10, downright=10,
        right=0, up=0, upright=0,
        left=None, upleft=None,
    ),
}
passage_board: BoardTemplate = base_board | {
    4: Square(
        up=3, upright=3,
        down=5, downright=5,
        left=14, upleft=14, downleft=14, 
        right=None,
    ),
    10: Square(
        down=9, downleft=9, 
        up=11, upleft=11, 
        right=12, upright=12, downright=12,
        left=None,
    ),
    12: Square(
        left=10, upleft=10, downleft=10,
        right=13, upright=13, downright=13,
        up=None, down=None,
    ),
    13: Square(
        left=12, upleft=12, downleft=12,
        right=14, upright=14, downright=14,
        up=None, down=None,
    ),
    14: Square(
        left=13, upleft=13, downleft=13,
        right=4, upright=4, downright=4,
        up=None, down=None,
    ),
}

