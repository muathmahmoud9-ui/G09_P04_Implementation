
import tkinter as tk
from tkinter import ttk

class PenteGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Intelligent Pente Player")
        self.root.geometry("1100x750")
        self.root.configure(bg="#141B29")

        self.board_size = 19
        self.cell_size = 32
        self.margin = 25

        self.board = [[0 for j in range(19)] for i in range(19)]
        self.current_player = 1

        self.game_mode = tk.StringVar(value="Human vs Human")
        self.depth = tk.IntVar(value=3)
        self.alpha_beta = tk.BooleanVar(value=True)

        self.create_interface()
        self.draw_board()

    def create_interface(self):
        header = tk.Label(
            self.root,
            text="PENTE AI",
            font=("Arial", 26, "bold"),
            bg="#141B29",
            fg="white"
        )
        header.pack(pady=5)

        self.status = tk.Label(
            self.root,
            text="White's Turn",
            font=("Arial", 15, "bold"),
            bg="#141B29",
            fg="#6EE7B7"
        )
        self.status.pack(pady=5)

        content = tk.Frame(self.root, bg="#141B29")
        content.pack(padx=20, pady=5)

        self.canvas = tk.Canvas(
            content,
            width=626,
            height=626,
            bg="#D4AE77",
            highlightthickness=0
        )
        self.canvas.pack(side="left", padx=(0, 20))

        self.canvas.bind("<Button-1>", self.place_stone)

        self.panel = tk.Frame(
            content,
            bg="#202B3C",
            width=350,
            height=626
        )
        self.panel.pack(side="right", fill="y")
        self.panel.pack_propagate(False)

        self.create_settings()
        self.create_capture_panel()
        self.create_statistics()

        tk.Button(
            self.panel,
            text="New Game",
            font=("Arial", 12, "bold"),
            bg="#3977C2",
            fg="white",
            command=self.new_game
        ).pack(fill="x", padx=20, pady=15)

    def create_label(self, text, size=11, bold=False):
        font_style = "bold" if bold else "normal"

        label = tk.Label(
            self.panel,
            text=text,
            font=("Arial", size, font_style),
            bg="#202B3C",
            fg="white",
            anchor="w"
        )
        label.pack(fill="x", padx=20, pady=4)

        return label

    def create_settings(self):
        self.create_label("GAME SETTINGS", 15, True)

        self.create_label("Game Mode")

        mode = ttk.Combobox(
            self.panel,
            textvariable=self.game_mode,
            values=[
                "Human vs Human",
                "Human vs AI",
                "AI vs AI"
            ],
            state="readonly"
        )
        mode.pack(fill="x", padx=20, pady=5)

        self.create_label("Search Depth")

        depth_box = ttk.Combobox(
            self.panel,
            textvariable=self.depth,
            values=[1, 2, 3, 4, 5],
            state="readonly"
        )
        depth_box.pack(fill="x", padx=20, pady=5)

        tk.Checkbutton(
            self.panel,
            text="Enable Alpha-Beta Pruning",
            variable=self.alpha_beta,
            bg="#202B3C",
            fg="white",
            selectcolor="#141B29",
            activebackground="#202B3C",
            activeforeground="white"
        ).pack(anchor="w", padx=15, pady=8)

        ttk.Separator(self.panel).pack(
            fill="x", padx=20, pady=10
        )

    def create_capture_panel(self):
        self.create_label("CAPTURED PAIRS", 15, True)

        self.white_captures = self.create_label(
            "White: 0 / 5"
        )

        self.black_captures = self.create_label(
            "Black: 0 / 5"
        )

        ttk.Separator(self.panel).pack(
            fill="x", padx=20, pady=10
        )

    def create_statistics(self):
        self.create_label("AI STATISTICS", 15, True)

        self.nodes_label = self.create_label(
            "Nodes searched: --"
        )

        self.pruned_label = self.create_label(
            "Nodes pruned: --"
        )

        self.time_label = self.create_label(
            "Search time: --"
        )

    def draw_board(self):
        self.canvas.delete("all")

        for i in range(self.board_size):
            position = self.margin + i * self.cell_size
            end = self.margin + 18 * self.cell_size

            self.canvas.create_line(
                self.margin, position, end, position,
                fill="#594127"
            )

            self.canvas.create_line(
                position, self.margin, position, end,
                fill="#594127"
            )

        for row, col in [(3, 3), (3, 15), (9, 9),
                         (15, 3), (15, 15)]:

            x = self.margin + col * self.cell_size
            y = self.margin + row * self.cell_size

            self.canvas.create_oval(
                x - 4, y - 4,
                x + 4, y + 4,
                fill="#594127",
                outline=""
            )

        for row in range(19):
            for col in range(19):
                if self.board[row][col] != 0:
                    self.draw_stone(row, col)

    def draw_stone(self, row, col):
        x = self.margin + col * self.cell_size
        y = self.margin + row * self.cell_size

        if self.board[row][col] == 1:
            color = "white"
        else:
            color = "black"

        self.canvas.create_oval(
            x - 13, y - 13,
            x + 13, y + 13,
            fill=color,
            outline="#333333"
        )

    def place_stone(self, event):
        if self.game_mode.get() != "Human vs Human":
            self.status.config(
                text="AI Mode is not connected yet",
                fg="#F87171"
            )
            return

        col = round((event.x - self.margin) / self.cell_size)
        row = round((event.y - self.margin) / self.cell_size)

        if not (0 <= row < 19 and 0 <= col < 19):
            return

        if self.board[row][col] != 0:
            self.status.config(
                text="Invalid Move: Position Occupied",
                fg="#F87171"
            )
            return

        self.board[row][col] = self.current_player

        self.draw_board()

        if self.current_player == 1:
            self.current_player = 2
            turn = "Black's Turn"
        else:
            self.current_player = 1
            turn = "White's Turn"

        self.status.config(text=turn, fg="#6EE7B7")

    def new_game(self):
        self.board = [[0 for j in range(19)] for i in range(19)]
        self.current_player = 1

        self.status.config(
            text="White's Turn",
            fg="#6EE7B7"
        )

        self.white_captures.config(text="White: 0 / 5")
        self.black_captures.config(text="Black: 0 / 5")

        self.nodes_label.config(text="Nodes searched: --")
        self.pruned_label.config(text="Nodes pruned: --")
        self.time_label.config(text="Search time: --")

        self.draw_board()
