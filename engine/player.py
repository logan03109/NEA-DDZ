#Defines a player

from __future__ import annotations

from enum import Enum
from typing import Iterable
from itertools import combinations
from .cards import Card
from .hand import Hand, Play


class PlayerRole(Enum):

    LANDLORD = "landlord"
    TENANT = "tenant"


class Player:

    def __init__(self, name: str) -> None:
        if not name.strip():
            raise ValueError("A player name cannot be empty.")
        self.name = name
        self.hand = Hand()
        self.role: PlayerRole | None = None
        self.points = 0
        self.games_won = 0
        self.games_played = 0

    def receive_cards(self, cards: Iterable[Card]) -> None:
        self.hand.add_cards(cards)

    def play_cards(self, selected_cards: Iterable[Card]) -> Play:
        return self.hand.make_play(selected_cards)

class BotPlayer(Player):
    def choose_play(self, previous_play: Play | None) -> tuple[Card, ...] | None:
        for size in range(len(self.hand.cards), 0, -1):
            for selected in combinations(self.hand.cards, size):
                try:
                    candidate = Play.from_cards(selected)
                except ValueError:
                    continue
                if previous_play is None or candidate.beats(previous_play):
                    return selected
        return None
