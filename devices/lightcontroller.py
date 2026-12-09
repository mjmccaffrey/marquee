"""Marquee Lighted Sign Project - lightcontroller"""

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from collections.abc import Callable, Sequence
import logging
from typing import ClassVar
from typing_extensions import override

import requests

from .bulb import Bulb
from .color import Color

log = logging.getLogger('marquee.' + __name__)


@dataclass(kw_only=True, repr=False)
class LightController(ABC):
    """ABC for any light controller."""
    bulb_comp: ClassVar[type[Bulb]]
    channel_count: ClassVar[int]
    trans_min: ClassVar[float]
 
    http: Callable 
    ip_address: str
    bulb_model: Bulb
    channel_first_index: int
    channels: Sequence['LightChannel'] = field(init=False)
    groups: dict[str, 'ChannelGroup'] = field(default_factory=dict)
    session: requests.Session = field(init=False)

    def __init_subclass__(cls, bulb_comp: type[Bulb]) -> None:
        cls.bulb_comp = bulb_comp

    def __post_init__(self) -> None:
        """Ensure bulb compatibility"""
        if not isinstance(self.bulb_model, self.bulb_comp):
            raise TypeError(
                f"Incompatible bulb model {self.bulb_model} "
                f"for controller {type(self).__name__}."
            )
        self.indices_in_group: dict[frozenset[int], str] = {
            frozenset(group.indices): name
            for name, group in self.groups.items()
        }

    @override
    def __str__(self) -> str:
        return f"{type(self).__name__} @ {self.ip_address}"
    
    @override
    def __repr__(self) -> str:
        return f"<{self}>"
    
    def close(self) -> None:
        """Clean up."""

    def update_channels(self, updates: Sequence['ChannelUpdate'], force: bool = False):
        """Effect updates, optionally forcing the updates 
           regardless of tracked state."""
        if force:
            updates_to_send = updates
        else:
            updates_to_send = [
                up
                for update in updates
                if (up := update.channel.updates_needed(update))
            ]
            # for u in updates_to_send:
            #     print(f"{u}")
        self.execute_channel_updates(updates=updates_to_send)

    @abstractmethod
    def update_channel_group(
        self, 
        updates: Sequence['ChannelUpdate'], 
        group: str, 
        force: bool = False,
    ):
        """Update a channel group, rather than individual channels."""
        raise RuntimeError("Method should not have been called.")

    @abstractmethod
    def calibrate(self) -> None:
        """Calibrate all channels."""
        
    @abstractmethod
    def execute_channel_updates(self, updates: Sequence['ChannelUpdate']) -> None:
        """Build and send commands via aiohttp asynchronously."""


@dataclass(kw_only=True, repr=False)
class LightChannel(ABC):
    """Protocol for any controller channel (light)."""
    index: int
    id: str
    controller: LightController
    brightness: int | float
    color: Color | None
    on: bool

    @override
    def __repr__(self):
        return f"Channel {self.index}"
    
    @abstractmethod
    def calibrate(self) -> None:
        """Initiate channel calibration."""

    @abstractmethod
    def _make_set_command(self, update: 'ChannelUpdate') -> 'ChannelCommand':
        """Produce dimmer API parameters from provided update."""

    # @abstractmethod
    # def _set(
    #     self, 
    #     brightness: int | None,
    #     transition: float | None,
    #     color: Color | None,
    #     on: bool | None,
    # ) -> None:
    #     """Build and send command via requests.
    #        Does not check current state."""

    def parameters_needing_update(self, update: 'ChannelUpdate') -> dict:
        """"""
        changes = {}
        if update.brightness is not None and self.brightness != update.brightness:
            changes['brightness'] = update.brightness
        if update.color is not None and self.color != update.color:
            changes['color'] = update.color
        if update.on is not None and self.on != update.on:
            changes['on'] = update.on
        return changes
    
    def updates_needed(self, update: 'ChannelUpdate') -> 'ChannelUpdate | None':
        """Return the updates required, or None."""
        parameters = self.parameters_needing_update(update)
        if parameters:
            return ChannelUpdate(
                channel=update.channel,
                transition=update.transition,  # !!!!!!!!!!
                **parameters,
            )

    def update_state(self, update: 'ChannelUpdate'):
        """Once the command has been sent without error,
           update the tracked state accordingly."""
        if update.brightness is not None:
            self.brightness = update.brightness
        if update.color is not None:
            self.color = update.color
        if update.on is not None:
            self.on = update.on


@dataclass(kw_only=True, repr=False)
class MockLightController(LightController, bulb_comp=Bulb):
    """"""


@dataclass(kw_only=True, repr=False)
class MockLightChannel(LightChannel):
    """"""


@dataclass(slots=True)
class ChannelUpdate:
    """Desired state of a light channel."""
    channel: LightChannel
    brightness: float | None = None
    transition: float | None = None
    color: Color | None = None
    on: bool | None = None


@dataclass(slots=True)
class ChannelCommand:
    """ Parameters for giving command to light controller. """
    channel: 'LightChannel'
    url: str
    params: dict

@dataclass
class ChannelGroup:
    """"""
    # name: str
    indices: Sequence[int]
    id: str

