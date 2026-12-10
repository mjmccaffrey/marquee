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
    turn_bounce: float = 0.1
    pulse_bounce: float = 0.01

    def __post_init__(self) -> None:
        """Initialize."""
        self.turn = gpiozero.Button(
            pin=self.turn_pin, bounce_time=self.turn_bounce,
        )
        self.turn.when_pressed = self.turn_closed
        self.turn.when_released = self.turn_opened
        self.pulse = gpiozero.Button(
            pin=self.pulse_pin, bounce_time=self.pulse_bounce,
        )
        self.pulse.when_pressed = self.pulse_closed
        self.pulse.when_released = self.pulse_opened
        self.reset()
        # assert not self.turn.is_active and not self.pulse.is_active

    def close(self) -> None:
        """Clean up."""
        self.turn.close()
        self.pulse.close()
        log.info(f"RotaryDial {self} closed.")

    def pulse_closed(self) -> None:
        assert self.turn.is_active
        self.counter += 1

    def pulse_opened(self) -> None:
        assert self.turn.is_active

    def turn_closed(self) -> None:
        # print('Turn started\n')
        pass

    def turn_opened(self) -> None:
        # print('Turn ended\n')
        if self.counter:
            self.value += str(self.counter % 10)
        self.counter = 0
        print(f"{self.value=}\r\n")

    def reset(self) -> None:
        self.counter = 0
        self.value = ''

