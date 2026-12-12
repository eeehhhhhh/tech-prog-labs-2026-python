
from dataclasses import dataclass
from enum import Enum
from typing import Protocol


class GameEventType(Enum):
    VICTORY = "victory"
    DEFEAT = "defeat"
    LEVEL_UP = "level_up"


@dataclass(frozen=True)
class GameEvent:
    type: GameEventType
    hero: object
    expedition: object


class GameEventListener(Protocol):
    def on_event(self, event: GameEvent) -> None:
        ...


class GameEventPublisher:
    def __init__(self):
        self._listeners = {}

    def subscribe(self, event_type, listener):
        self._listeners.setdefault(event_type, []).append(listener)

    def unsubscribe(self, event_type, listener):
        listeners = self._listeners.get(event_type, [])
        if listener in listeners:
            listeners.remove(listener)

    def publish(self, event):
        for listener in tuple(self._listeners.get(event.type, [])):
            listener.on_event(event)
