class Node:
    def __init__(self, card):
        self.card = card
        self.next = None


class LinkedList:
    def __init__(self):
        self.head = None
        self._size = 0

    def append(self, card):
        new_node = Node(card)
        if self.head is None:
            self.head = new_node
        else:
            cur = self.head
            while cur.next:
                cur = cur.next
            cur.next = new_node
        self._size += 1

    def pop(self):
        if self.head is None:
            return None
        if self.head.next is None:
            card = self.head.card
            self.head = None
            self._size -= 1
            return card
        cur = self.head
        while cur.next.next:
            cur = cur.next
        card = cur.next.card
        cur.next = None
        self._size -= 1
        return card

    def peek(self):
        if self.head is None:
            return None
        cur = self.head
        while cur.next:
            cur = cur.next
        return cur.card

    def split_from(self, index):
        all_cards = self.to_list()
        keep = all_cards[:index]
        take = all_cards[index:]
        self.head = None
        self._size = 0
        for card in keep:
            self.append(card)
        return take

    def to_list(self):
        result = []
        cur = self.head
        while cur:
            result.append(cur.card)
            cur = cur.next
        return result

    def size(self):
        return self._size

    def is_empty(self):
        return self.head is None
