SUITS = ['♠', '♥', '♦', '♣']
RANKS = ['A', '2', '3', '4', '5', '6', '7', '8', '9', '10', 'J', 'Q', 'K']
RED_SUITS = {'♥', '♦'}
RANK_VALUE = {rank: i for i, rank in enumerate(RANKS)}


class Card:
    def __init__(self, suit, rank):
        self.suit = suit
        self.rank = rank
        self.face_up = False

    def flip_up(self):
        self.face_up = True

    def flip_down(self):
        self.face_up = False

    def is_red(self):
        return self.suit in RED_SUITS

    def value(self):
        return RANK_VALUE[self.rank]

    def __str__(self):
        return f"{self.rank}{self.suit}" if self.face_up else "??"
