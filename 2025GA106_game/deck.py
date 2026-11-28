import random
from card import Card, SUITS, RANKS


def build_deck():
    deck = [Card(suit, rank) for suit in SUITS for rank in RANKS]
    random.shuffle(deck)
    return deck
