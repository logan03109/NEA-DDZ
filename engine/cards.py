# This file defines what a card is.
# Suit is an Enum that a card takes that has 4 suits, and
# similarly rank is also an Enum, an IntEnum, so
# every card has a number
#The Rank IntEnum is important as it represents the strength of the hand
from __future__ import annotations

from dataclasses import dataclass
from enum import Enum, IntEnum


class Suit(Enum):

    CLUBS = "clubs"
    DIAMONDS = "diamonds"
    HEARTS = "hearts"
    SPADES = "spades"


class Rank(IntEnum):
    THREE = 3
    FOUR = 4
    FIVE = 5
    SIX = 6
    SEVEN = 7
    EIGHT = 8
    NINE = 9
    TEN = 10
    JACK = 11
    QUEEN = 12
    KING = 13
    ACE = 14
    TWO = 15
    SMALL_JOKER = 16
    BIG_JOKER = 17


_RANK_LABELS: dict[Rank, str] = {
    Rank.THREE: "3",
    Rank.FOUR: "4",
    Rank.FIVE: "5",
    Rank.SIX: "6",
    Rank.SEVEN: "7",
    Rank.EIGHT: "8",
    Rank.NINE: "9",
    Rank.TEN: "10",
    Rank.JACK: "J",
    Rank.QUEEN: "Q",
    Rank.KING: "K",
    Rank.ACE: "A",
    Rank.TWO: "2",
    Rank.SMALL_JOKER: "Small Joker",
    Rank.BIG_JOKER: "Big Joker",
}

#Card represents one individual card.
#Card "has a" Rank and a suit, they are a composition
@dataclass(frozen=True, slots=True) #creates setupcode for rank and suit, frozen makes a card object unchangable after creation, slots ensures each class only contains the fields the class defines
class Card:
    rank: Rank
    suit: Suit | None = None

    #function validates the card after creation
    #if joker cards have a suit, or non joker cards do not have a suit, stops the program and raises the error
    def __post_init__(self) -> None:
        is_joker = self.rank in {Rank.SMALL_JOKER, Rank.BIG_JOKER}
        if is_joker and self.suit is not None:
            raise ValueError("Jokers must not have a suit.")
        if not is_joker and self.suit is None:
            raise ValueError("Non-joker cards must have a suit.")

    #creates a more readable version of the card
    @property
    def label(self) -> str:
        rank_label = _RANK_LABELS[self.rank]
        if self.suit is None:
            return rank_label#happens if joker
        else:
            return f"{rank_label} of {self.suit.value}"#happens if not joker

    #returns the "strength" of the card, just a getter method for the rank of the card
    @property
    def strength(self) -> int:
        return int(self.rank)

    #defines how a card is shown as text. Called automatically when using print(card) or str(card)
    def __str__(self) -> str:\
        return self.label

#builds the 54 cards using the methods above, returns card objects, deck reset method calls this function before shuffling, and can be
#called by tests to create unshuffled cards. Deck Shuffle randomises this returned list
def create_standard_deck() -> list[Card]:
    """Create a new ordered 54-card Dou Dizhu deck.

    Each call returns fresh ``Card`` objects: ``Deck.reset()`` can safely call
    this function before shuffling, and tests can call it to get predictable
    unshuffled cards.  ``Deck.shuffle()`` will randomise the returned list.
    """
    ordinary_ranks = tuple(rank for rank in Rank if rank < Rank.SMALL_JOKER)
    cards = [Card(rank, suit) for rank in ordinary_ranks for suit in Suit]
    cards.extend((Card(Rank.SMALL_JOKER), Card(Rank.BIG_JOKER)))
    return cards
