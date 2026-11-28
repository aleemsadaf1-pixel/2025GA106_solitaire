import tkinter as tk
from tkinter import messagebox
from game import Solitaire
from card import SUITS

CARD_W = 80
CARD_H = 110
HPAD = 12
TOP_Y = 20
TAB_Y = 160
FD_OFF = 18
FU_OFF = 28

COL_X = [HPAD + i * (CARD_W + HPAD) for i in range(7)]
STOCK_X = COL_X[0]
WASTE_X = COL_X[1]
FOUND_X = COL_X[3:]

CANVAS_W = HPAD + 7 * (CARD_W + HPAD)
CANVAS_H = 620


class SolitaireGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Klondike Solitaire - CSC200")
        self.root.configure(bg="#0f3d22")
        self.root.resizable(False, False)

        self.game = Solitaire()
        self.selected = None
        self.regions = []

        self._build_ui()
        self.refresh()

    def _build_ui(self):
        top_bar = tk.Frame(self.root, bg="#0f3d22")
        top_bar.pack(fill=tk.X, padx=10, pady=8)

        btn_cfg = {
            "bg": "#145230",
            "fg": "#e0ffe0",
            "activebackground": "#1e7a40",
            "activeforeground": "white",
            "font": ("Segoe UI", 9, "bold"),
            "bd": 0,
            "padx": 12,
            "pady": 6,
            "cursor": "hand2",
        }

        tk.Button(top_bar, text="New Game (N)", command=self.new_game, **btn_cfg).pack(side=tk.LEFT, padx=(0, 6))
        tk.Button(top_bar, text="Undo (U)", command=self.do_undo, **btn_cfg).pack(side=tk.LEFT, padx=(0, 6))
        tk.Button(top_bar, text="Redo (R)", command=self.do_redo, **btn_cfg).pack(side=tk.LEFT, padx=(0, 6))
        tk.Button(top_bar, text="Hint (H)", command=self.do_hint, **btn_cfg).pack(side=tk.LEFT, padx=(0, 10))

        self.status_var = tk.StringVar(value="Click stock to draw. Click a card to select, then click destination.")
        tk.Label(
            top_bar,
            textvariable=self.status_var,
            bg="#0f3d22",
            fg="#9dffc0",
            font=("Segoe UI", 9),
            anchor="w",
            justify=tk.LEFT,
            wraplength=280,
        ).pack(side=tk.LEFT, fill=tk.X, expand=True)

        self.canvas = tk.Canvas(
            self.root,
            width=CANVAS_W,
            height=CANVAS_H,
            bg="#1e6b42",
            highlightthickness=0,
        )
        self.canvas.pack(padx=10, pady=(0, 10))

        self.canvas.bind("<Button-1>", self._on_canvas_click)
        self.canvas.bind("<Double-Button-1>", self._on_canvas_double_click)
        self.root.bind("<Key>", self._on_key)

    def _on_key(self, event):
        key = event.keysym.lower()
        if key == "d":
            self._do_draw()
        elif key == "u":
            self.do_undo()
        elif key == "r":
            self.do_redo()
        elif key == "h":
            self.do_hint()
        elif key == "n":
            self.new_game()

    def _add_region(self, x, y, w, h, rtype, **kwargs):
        self.regions.append({"x1": x, "y1": y, "x2": x + w, "y2": y + h, "type": rtype, **kwargs})

    def _hit(self, mx, my):
        for region in reversed(self.regions):
            if region["x1"] <= mx <= region["x2"] and region["y1"] <= my <= region["y2"]:
                return region
        return None

    def refresh(self):
        self.canvas.delete("all")
        self.regions = []
        self._draw_stock()
        self._draw_waste()
        self._draw_foundations()
        self._draw_tableau()

    def _draw_empty_slot(self, x, y, label=""):
        self.canvas.create_rectangle(
            x, y, x + CARD_W, y + CARD_H,
            fill="#186038", outline="#2a9955", width=2, dash=(4, 4)
        )
        if label:
            self.canvas.create_text(
                x + CARD_W // 2, y + CARD_H // 2,
                text=label, fill="#2a9955", font=("Segoe UI", 18, "bold")
            )

    def _draw_card(self, x, y, card, highlighted=False):
        outline = "#ffd700" if highlighted else "#555555"
        width = 3 if highlighted else 1

        if card.face_up:
            self.canvas.create_rectangle(
                x, y, x + CARD_W, y + CARD_H,
                fill="white", outline=outline, width=width
            )
            color = "#cc1111" if card.is_red() else "#111111"
            self.canvas.create_text(
                x + 8, y + 6, text=card.rank, anchor="nw",
                fill=color, font=("Segoe UI", 11, "bold")
            )
            self.canvas.create_text(
                x + 8, y + 23, text=card.suit, anchor="nw",
                fill=color, font=("Segoe UI", 11)
            )
            self.canvas.create_text(
                x + CARD_W // 2, y + CARD_H // 2, text=card.suit,
                fill=color, font=("Segoe UI", 24)
            )
            self.canvas.create_text(
                x + CARD_W - 8, y + CARD_H - 6, text=card.rank, anchor="se",
                fill=color, font=("Segoe UI", 11, "bold")
            )
        else:
            self.canvas.create_rectangle(
                x, y, x + CARD_W, y + CARD_H,
                fill="#1a3580", outline=outline, width=width
            )
            self.canvas.create_rectangle(
                x + 6, y + 6, x + CARD_W - 6, y + CARD_H - 6,
                outline="#4466cc", width=1
            )
            self.canvas.create_text(
                x + CARD_W // 2, y + CARD_H // 2,
                text="✦", fill="#4466cc", font=("Segoe UI", 16)
            )

    def _draw_stock(self):
        x, y = STOCK_X, TOP_Y
        if self.game.stockpile.is_empty():
            self._draw_empty_slot(x, y, "↺")
        else:
            self.canvas.create_rectangle(
                x, y, x + CARD_W, y + CARD_H,
                fill="#1a3580", outline="#555555", width=1
            )
            self.canvas.create_rectangle(
                x + 6, y + 6, x + CARD_W - 6, y + CARD_H - 6,
                outline="#4466cc", width=1
            )
            self.canvas.create_text(
                x + CARD_W // 2, y + CARD_H // 2,
                text=str(self.game.stockpile.size()),
                fill="white", font=("Segoe UI", 16, "bold")
            )
        self.canvas.create_text(
            x + CARD_W // 2, y + CARD_H + 10,
            text="STOCK", fill="#5dba85", font=("Segoe UI", 8, "bold")
        )
        self._add_region(x, y, CARD_W, CARD_H, "stock")

    def _draw_waste(self):
        x, y = WASTE_X, TOP_Y
        card = self.game.waste.peek()
        if card is None:
            self._draw_empty_slot(x, y, "?")
        else:
            highlighted = self.selected is not None and self.selected.get("source") == "waste"
            self._draw_card(x, y, card, highlighted=highlighted)
        self.canvas.create_text(
            x + CARD_W // 2, y + CARD_H + 10,
            text="WASTE", fill="#5dba85", font=("Segoe UI", 8, "bold")
        )
        self._add_region(x, y, CARD_W, CARD_H, "waste")

    def _draw_foundations(self):
        for i, suit in enumerate(SUITS):
            x, y = FOUND_X[i], TOP_Y
            top = self.game.foundation[suit].peek()
            if top is None:
                self._draw_empty_slot(x, y, suit)
            else:
                self._draw_card(x, y, top)
            self.canvas.create_text(
                x + CARD_W // 2, y + CARD_H + 10,
                text=f"{suit} FOUND", fill="#5dba85", font=("Segoe UI", 8, "bold")
            )
            self._add_region(x, y, CARD_W, CARD_H, "foundation", suit=suit)

    def _draw_tableau(self):
        for col in range(7):
            x = COL_X[col]
            cards = self.game.tableau[col].to_list()
            if not cards:
                self._draw_empty_slot(x, TAB_Y, "K")
                self._add_region(x, TAB_Y, CARD_W, CARD_H, "empty_tableau", col=col)
                continue

            y = TAB_Y
            for idx, card in enumerate(cards):
                is_last = idx == len(cards) - 1
                highlighted = (
                    self.selected is not None
                    and self.selected.get("source") == "tableau"
                    and self.selected.get("col") == col
                    and idx >= self.selected.get("card_idx", 9999)
                )
                self._draw_card(x, y, card, highlighted=highlighted)
                step = FD_OFF if not card.face_up else FU_OFF
                h_region = CARD_H if is_last else step
                self._add_region(x, y, CARD_W, h_region, "tableau", col=col, card_idx=idx)
                if not is_last:
                    y += step

    def _on_canvas_click(self, event):
        self.on_click(self._hit(event.x, event.y))

    def _on_canvas_double_click(self, event):
        self.on_double_click(self._hit(event.x, event.y))

    def on_click(self, region):
        if region is None:
            self.selected = None
            self.refresh()
            return

        rtype = region["type"]

        if rtype == "stock":
            self.selected = None
            self._do_draw()

        elif rtype == "waste":
            if self.selected:
                self.selected = None
            elif self.game.waste.peek():
                self.selected = {"source": "waste"}
            self.refresh()

        elif rtype == "foundation":
            if self.selected:
                src = self.selected.get("source")
                if src == "waste":
                    _, msg = self.game.move_waste_to_foundation()
                elif src == "tableau":
                    _, msg = self.game.move_tableau_to_foundation(self.selected["col"])
                else:
                    msg = ""
                self.selected = None
                if msg:
                    self.status_var.set(msg)
                self.refresh()
                self._check_win()

        elif rtype == "tableau":
            col = region["col"]
            card_idx = region["card_idx"]
            cards = self.game.tableau[col].to_list()
            card = cards[card_idx] if card_idx < len(cards) else None

            if self.selected:
                src = self.selected.get("source")
                if src == "waste":
                    _, msg = self.game.move_waste_to_tableau(col)
                elif src == "tableau":
                    src_col = self.selected["col"]
                    src_idx = self.selected["card_idx"]
                    if src_col == col:
                        self.selected = None
                        self.refresh()
                        return
                    _, msg = self.game.move_tableau_to_tableau(src_col, col, src_idx)
                else:
                    msg = ""
                self.selected = None
                if msg:
                    self.status_var.set(msg)
                self.refresh()
                self._check_win()
            else:
                if card and card.face_up:
                    self.selected = {"source": "tableau", "col": col, "card_idx": card_idx}
                self.refresh()

        elif rtype == "empty_tableau":
            col = region["col"]
            if self.selected:
                src = self.selected.get("source")
                if src == "waste":
                    _, msg = self.game.move_waste_to_tableau(col)
                elif src == "tableau":
                    _, msg = self.game.move_tableau_to_tableau(
                        self.selected["col"], col, self.selected["card_idx"]
                    )
                else:
                    msg = ""
                self.selected = None
                if msg:
                    self.status_var.set(msg)
                self.refresh()
                self._check_win()

    def on_double_click(self, region):
        if region is None:
            return
        rtype = region["type"]
        msg = ""
        if rtype == "waste":
            _, msg = self.game.move_waste_to_foundation()
        elif rtype == "tableau":
            col = region["col"]
            cards = self.game.tableau[col].to_list()
            if region["card_idx"] == len(cards) - 1:
                _, msg = self.game.move_tableau_to_foundation(col)
        if msg:
            self.selected = None
            self.status_var.set(msg)
            self.refresh()
            self._check_win()

    def _do_draw(self):
        self.selected = None
        _, msg = self.game.draw_stock()
        self.status_var.set(msg)
        self.refresh()

    def do_undo(self):
        self.selected = None
        _, msg = self.game.undo()
        self.status_var.set(msg)
        self.refresh()

    def do_redo(self):
        self.selected = None
        _, msg = self.game.redo()
        self.status_var.set(msg)
        self.refresh()

    def do_hint(self):
        self.status_var.set("Hint: " + self.game.get_hint())

    def new_game(self):
        self.game = Solitaire()
        self.selected = None
        self.status_var.set("New game started! Good luck!")
        self.refresh()

    def _check_win(self):
        if self.game.check_win():
            messagebox.showinfo("You Won!", "Congratulations! You won!\nStarting a new game...")
            self.new_game()
