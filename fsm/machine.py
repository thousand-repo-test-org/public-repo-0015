"""Declarative finite state machine with guarded transitions and hooks."""

from dataclasses import dataclass, field
from typing import Any, Callable


class TransitionError(Exception):
    pass


@dataclass
class Transition:
    event: str
    source: str
    target: str
    guard: Callable[[dict], bool] | None = None
    on_transition: Callable[[dict], None] | None = None


@dataclass
class StateMachine:
    initial: str
    transitions: list[Transition]
    state: str = ""
    history: list[tuple[str, str, str]] = field(default_factory=list)

    def __post_init__(self):
        self.state = self.state or self.initial
        self._by_event: dict[tuple[str, str], list[Transition]] = {}
        for t in self.transitions:
            self._by_event.setdefault((t.event, t.source), []).append(t)

    def can(self, event: str, context: dict[str, Any] | None = None) -> bool:
        context = context or {}
        return any(
            t.guard is None or t.guard(context)
            for t in self._by_event.get((event, self.state), [])
        )

    def fire(self, event: str, context: dict[str, Any] | None = None) -> str:
        context = context or {}
        candidates = self._by_event.get((event, self.state), [])
        if not candidates:
            raise TransitionError(f"event {event!r} not valid in state {self.state!r}")
        for t in candidates:
            if t.guard is None or t.guard(context):
                previous = self.state
                self.state = t.target
                self.history.append((event, previous, t.target))
                if t.on_transition:
                    t.on_transition(context)
                return self.state
        raise TransitionError(f"all guards rejected event {event!r} in state {self.state!r}")
