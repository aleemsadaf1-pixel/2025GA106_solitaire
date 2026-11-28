from card import SUITS
from stack import Stack
from queue_ds import Queue
from linked_list import LinkedList
from deck import build_deck


class Solitaire:
    def __init__(self):
        self.tableau = [LinkedList() for _ in range(7)]
        self.foundation = {suit: Stack() for suit in SUITS}
        self.stockpile = Queue()
        self.waste = Stack()
        self.undo_stack = Stack()
        self.redo_stack = Stack()
        self.card_location = {}
        self._setup()

    def _setup(self):
        deck = build_deck()
        idx = 0
        for col in range(7):
            for row in range(col + 1):
                card = deck[idx]
                idx += 1
                if row == col:
                    card.flip_up()
                self.tableau[col].append(card)
                self.card_location[id(card)] = f"tableau-{col}"
        for card in deck[idx:]:
            self.stockpile.enqueue(card)
            self.card_location[id(card)] = "stockpile"

    def draw_stock(self):
        if self.stockpile.is_empty():
            if self.waste.is_empty():
                return False, "Both stock and waste are empty!"
            recycled = []
            while not self.waste.is_empty():
                card = self.waste.pop()
                card.flip_down()
                self.stockpile.enqueue(card)
                self.card_location[id(card)] = "stockpile"
                recycled.append(card)
            self._save_undo(("recycle", recycled))
            return True, "Recycled waste back to stock."

        card = self.stockpile.dequeue()
        card.flip_up()
        self.waste.push(card)
        self.card_location[id(card)] = "waste"
        self._save_undo(("draw", card))
        return True, f"Drew {card} from stock."

    def _can_place_on_tableau(self, card, dst_col):
        top = self.tableau[dst_col].peek()
        if top is None:
            return card.rank == 'K'
        if not top.face_up:
            return False
        return (card.is_red() != top.is_red()) and (card.value() == top.value() - 1)

    def _can_place_on_foundation(self, card, suit):
        if card.suit != suit:
            return False
        top = self.foundation[suit].peek()
        if top is None:
            return card.rank == 'A'
        return card.value() == top.value() + 1

    def move_waste_to_tableau(self, dst_col):
        card = self.waste.peek()
        if card is None:
            return False, "Waste pile is empty."
        if not self._can_place_on_tableau(card, dst_col):
            return False, f"Cannot place {card} on column {dst_col}."
        self.waste.pop()
        self.tableau[dst_col].append(card)
        self.card_location[id(card)] = f"tableau-{dst_col}"
        self._save_undo(("waste_to_tab", card, dst_col))
        return True, f"Moved {card} to column {dst_col}."

    def move_waste_to_foundation(self):
        card = self.waste.peek()
        if card is None:
            return False, "Waste pile is empty."
        if not self._can_place_on_foundation(card, card.suit):
            return False, f"Cannot place {card} on foundation yet."
        self.waste.pop()
        self.foundation[card.suit].push(card)
        self.card_location[id(card)] = f"foundation-{card.suit}"
        self._save_undo(("waste_to_found", card))
        return True, f"Moved {card} to foundation!"

    def move_tableau_to_tableau(self, src, dst, from_index=None):
        cards = self.tableau[src].to_list()
        if not cards:
            return False, f"Column {src} is empty."
        if from_index is None:
            from_index = len(cards) - 1
        if from_index < 0 or from_index >= len(cards) or not cards[from_index].face_up:
            return False, "Cannot move a face-down card."
        if not self._can_place_on_tableau(cards[from_index], dst):
            return False, f"Cannot place {cards[from_index]} on column {dst}."

        taken = self.tableau[src].split_from(from_index)
        flipped = False
        new_top = self.tableau[src].peek()
        if new_top and not new_top.face_up:
            new_top.flip_up()
            flipped = True

        for card in taken:
            self.tableau[dst].append(card)
            self.card_location[id(card)] = f"tableau-{dst}"
        self._save_undo(("tab_to_tab", taken, src, dst, flipped))
        return True, f"Moved {len(taken)} card(s) from col {src} to col {dst}."

    def move_tableau_to_foundation(self, src):
        card = self.tableau[src].peek()
        if card is None or not card.face_up:
            return False, f"No face-up card on column {src}."
        if not self._can_place_on_foundation(card, card.suit):
            return False, f"Cannot place {card} on foundation yet."

        self.tableau[src].pop()
        flipped = False
        new_top = self.tableau[src].peek()
        if new_top and not new_top.face_up:
            new_top.flip_up()
            flipped = True

        self.foundation[card.suit].push(card)
        self.card_location[id(card)] = f"foundation-{card.suit}"
        self._save_undo(("tab_to_found", card, src, flipped))
        return True, f"Moved {card} to foundation!"

    def _save_undo(self, move):
        self.undo_stack.push(move)
        while not self.redo_stack.is_empty():
            self.redo_stack.pop()

    def undo(self):
        move = self.undo_stack.pop()
        if move is None:
            return False, "Nothing to undo."

        action = move[0]
        if action == "draw":
            card = move[1]
            self.waste.pop()
            card.flip_down()
            self.stockpile.enqueue_front(card)
            self.card_location[id(card)] = "stockpile"
            msg = f"Undo: returned {card} to stock."
        elif action == "recycle":
            recycled = move[1]
            while not self.stockpile.is_empty():
                self.stockpile.dequeue()
            for card in reversed(recycled):
                card.flip_up()
                self.waste.push(card)
                self.card_location[id(card)] = "waste"
            msg = "Undo: restored waste pile."
        elif action == "waste_to_tab":
            card, col = move[1], move[2]
            self.tableau[col].pop()
            card.flip_up()
            self.waste.push(card)
            self.card_location[id(card)] = "waste"
            msg = f"Undo: returned {card} to waste."
        elif action == "waste_to_found":
            card = move[1]
            self.foundation[card.suit].pop()
            card.flip_up()
            self.waste.push(card)
            self.card_location[id(card)] = "waste"
            msg = f"Undo: returned {card} to waste."
        elif action == "tab_to_tab":
            taken, src, dst, flipped = move[1], move[2], move[3], move[4]
            for _ in taken:
                self.tableau[dst].pop()
            if flipped:
                new_top = self.tableau[src].peek()
                if new_top:
                    new_top.flip_down()
            for card in taken:
                self.tableau[src].append(card)
                self.card_location[id(card)] = f"tableau-{src}"
            msg = f"Undo: returned {len(taken)} card(s) to col {src}."
        elif action == "tab_to_found":
            card, src, flipped = move[1], move[2], move[3]
            self.foundation[card.suit].pop()
            if flipped:
                new_top = self.tableau[src].peek()
                if new_top:
                    new_top.flip_down()
            self.tableau[src].append(card)
            self.card_location[id(card)] = f"tableau-{src}"
            msg = f"Undo: returned {card} to col {src}."
        else:
            msg = "Undo complete."

        self.redo_stack.push(move)
        return True, msg

    def redo(self):
        move = self.redo_stack.pop()
        if move is None:
            return False, "Nothing to redo."

        action = move[0]
        if action == "draw":
            card = self.stockpile.dequeue()
            card.flip_up()
            self.waste.push(card)
            self.card_location[id(card)] = "waste"
            msg = f"Redo: drew {card} from stock."
        elif action == "recycle":
            while not self.waste.is_empty():
                card = self.waste.pop()
                card.flip_down()
                self.stockpile.enqueue(card)
                self.card_location[id(card)] = "stockpile"
            msg = "Redo: recycled waste back to stock."
        elif action == "waste_to_tab":
            card, col = move[1], move[2]
            self.waste.pop()
            self.tableau[col].append(card)
            self.card_location[id(card)] = f"tableau-{col}"
            msg = f"Redo: moved {card} to column {col}."
        elif action == "waste_to_found":
            card = move[1]
            self.waste.pop()
            self.foundation[card.suit].push(card)
            self.card_location[id(card)] = f"foundation-{card.suit}"
            msg = f"Redo: moved {card} to foundation!"
        elif action == "tab_to_tab":
            taken, src, dst, flipped = move[1], move[2], move[3], move[4]
            for _ in taken:
                self.tableau[src].pop()
            if flipped:
                new_top = self.tableau[src].peek()
                if new_top:
                    new_top.flip_up()
            for card in taken:
                self.tableau[dst].append(card)
                self.card_location[id(card)] = f"tableau-{dst}"
            msg = f"Redo: moved {len(taken)} card(s) to col {dst}."
        elif action == "tab_to_found":
            card, src, flipped = move[1], move[2], move[3]
            self.tableau[src].pop()
            if flipped:
                new_top = self.tableau[src].peek()
                if new_top:
                    new_top.flip_up()
            self.foundation[card.suit].push(card)
            self.card_location[id(card)] = f"foundation-{card.suit}"
            msg = f"Redo: moved {card} to foundation!"
        else:
            msg = "Redo complete."

        self.undo_stack.push(move)
        return True, msg

    def check_win(self):
        return all(self.foundation[suit].size() == 13 for suit in SUITS)

    def get_hint(self):
        hints = []
        wc = self.waste.peek()
        if wc:
            if self._can_place_on_foundation(wc, wc.suit):
                hints.append(f"Move waste ({wc}) to {wc.suit} foundation")
            for col in range(7):
                if self._can_place_on_tableau(wc, col):
                    hints.append(f"Move waste ({wc}) to column {col}")
        for src in range(7):
            cards = self.tableau[src].to_list()
            for i, card in enumerate(cards):
                if not card.face_up:
                    continue
                if i == len(cards) - 1 and self._can_place_on_foundation(card, card.suit):
                    hints.append(f"Move col {src} ({card}) to {card.suit} foundation")
                for dst in range(7):
                    if src != dst and self._can_place_on_tableau(card, dst):
                        hints.append(f"Move col {src} ({card}) to column {dst}")
        if hints:
            return hints[0]
        return "No obvious moves. Try drawing from stock."
