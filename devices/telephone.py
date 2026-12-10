"""Marquee Lighted Sign Project - telephone"""

from collections.abc import Callable
from dataclasses import dataclass, field
import logging
from typing_extensions import override

import gpiozero

from schemas import (
    Control, ControlInterrupt, ControlAction, ControlName,
    InterruptSource, Interrupt,
)

log = logging.getLogger('marquee.' + __name__)


@dataclass
class RotaryDial(Control):
    """Supports a rotary telephone dial."""
    turn_pin: int
    pulse_pin: int

    def __post_init__(self) -> None:
        """Initialize."""
        self.turn = gpiozero.Button(self.turn_pin)
        self.turn.when_pressed = lambda: print('turn closed')
        self.turn.when_released = lambda: print('turn opened')
        self.pulse = gpiozero.Button(self.pulse_pin)
        self.pulse.when_pressed = lambda: print('Pulse closed')
        self.pulse.when_released = lambda: print('Pulse opened')
        # assert not self.turn.is_active and not self.pulse.is_active

    @override
    def __repr__(self) -> str:
        return f"<{self}>"
    
    @override
    def __str__(self) -> str:
        return self.name

    def close(self) -> None:
        """Clean up."""
        self.turn.close()
        self.pulse.close()
        log.info(f"RotaryDial {self} closed.")

    def pulse_action(self) -> None:
        assert self.turn.is_active

    def turn_action(self) -> None:
        assert self.turn.is_active
