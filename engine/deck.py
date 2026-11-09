#this file manages the temporary mutable deck during round setup


import random

from __future__ import annotations
from .cards import Card, create_standard_deck


class Deck:
    def __init__(self) -> None:
        self.cards: list[Card] = []
        self.reset()

    #method to reset the cards in a deck, calls create standard deck
    def reset(self) -> None:
        self.cards = create_standard_deck()

    #shuffles the order of the deck
    def shuffle(self) -> None:
        random.shuffle(self.cards)


    def draw(self, amount: int = 1) -> list[Card]:
        """Remove and return cards from the top of the deck.

        This is useful for testing, while ``deal`` is the normal setup method.
        A request for more cards than remain is rejected to avoid silently
        producing an incomplete game.
        """
        if amount < 1:
            raise ValueError("The number of cards drawn must be at least one.")
        if amount > len(self.cards):
            raise ValueError("There are not enough cards left in the deck.")
        drawn = self.cards[:amount]
        del self.cards[:amount]
        return drawn

    def deal(self) -> tuple[list[list[Card]], list[Card]]:
        """Deal three 17-card hands and leave three centre cards.

        The returned hands are plain lists so ``Game`` can give each one to a
        ``Hand`` object.  Call this only after ``shuffle`` in a real game.
        """
        if len(self.cards) != 54:
            raise ValueError("A round can only be dealt from a complete deck.")

        hands = [self.draw(17) for _ in range(3)]
        centre_cards = self.draw(3)
        return hands, centre_cards
