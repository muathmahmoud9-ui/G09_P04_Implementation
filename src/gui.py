
import tkinter as tk
from tkinter import ttk
from game import GameState, WHITE, BLACK
from search import best_move
from concurrent.futures import ThreadPoolExecutor

class PenteGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Intelligent Pente Player")
        self.root.geometry("1100x750")
        self.root.protocol("WM_DELETE_WINDOW", self.close)
        self.root.configure(bg="#141B29")

        self.board_size = 19
        self.cell_size = 32
        self.margin = 25

        self.state = GameState(self.board_size)
        self.board = self.state.board
        self.active_mode = "Human vs Human"
        self.executor = ThreadPoolExecutor(max_workers=1)
        self.future = None
        self.generation = 0

        self.size_choice = tk.IntVar(value=19)
        self.game_mode = tk.StringVar(value="Human vs Human")
        self.depth = tk.IntVar(value=1)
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
        label.pack(fill="x", padx=20, pady=2)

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

        self.create_label("Board Size")
        ttk.Combobox(self.panel, textvariable=self.size_choice, values=[9, 13, 19], state="readonly").pack(fill="x", padx=20, pady=3)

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
            end = self.margin + (self.board_size - 1) * self.cell_size

            self.canvas.create_line(
                self.margin, position, end, position,
                fill="#594127"
            )

            self.canvas.create_line(
                position, self.margin, position, end,
                fill="#594127"
            )

        mid = self.board_size // 2
        edge = self.board_size - 4
        for row, col in [(3, 3), (3, edge), (mid, mid), (edge, 3), (edge, edge)]:

            x = self.margin + col * self.cell_size
            y = self.margin + row * self.cell_size

            self.canvas.create_oval(
                x - 4, y - 4,
                x + 4, y + 4,
                fill="#594127",
                outline=""
            )

        for row in range(self.board_size):
            for col in range(self.board_size):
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
            x - self.cell_size * 0.4, y - self.cell_size * 0.4,
            x + self.cell_size * 0.4, y + self.cell_size * 0.4,
            fill=color,
            outline="#333333"
        )

    def place_stone(self, event):
        if self.state.is_terminal() or self.is_ai_turn():
            return
        col = round((event.x - self.margin) / self.cell_size)
        row = round((event.y - self.margin) / self.cell_size)
        try:
            self.state.apply((row, col))
        except ValueError as error:
            self.status.config(text=str(error), fg="#F87171")
            return
        self.refresh_game()
        self.schedule_ai()

    def refresh_game(self):
        self.draw_board()
        self.white_captures.config(text=f"White: {self.state.captures[WHITE] // 2} / 5")
        self.black_captures.config(text=f"Black: {self.state.captures[BLACK] // 2} / 5")
        winner = self.state.winner()
        if winner == WHITE:
            text = "White Wins!"
        elif winner == BLACK:
            text = "Black Wins!"
        elif winner == 0:
            text = "Draw!"
        else:
            text = "White's Turn" if self.state.player == WHITE else "Black's Turn"
        self.status.config(text=text, fg="#6EE7B7")

    def is_ai_turn(self):
        return self.active_mode == "AI vs AI" or (
            self.active_mode == "Human vs AI" and self.state.player == BLACK
        )

    def schedule_ai(self):
        if self.state.is_terminal() or not self.is_ai_turn():
            return
        generation = self.generation
        self.root.after(150, lambda: self.ai_move(generation))

    def ai_move(self, generation):
        if generation != self.generation or self.state.is_terminal() or not self.is_ai_turn():
            return
        if self.future is not None and not self.future.done():
            self.root.after(100, lambda: self.ai_move(generation))
            return
        self.status.config(text="AI is thinking...")
        self.future = self.executor.submit(best_move, self.state.copy(), self.depth.get(), self.alpha_beta.get())
        self.poll_ai(generation, self.future)

    def poll_ai(self, generation, future):
        if generation != self.generation:
            return
        if not future.done():
            self.root.after(100, lambda: self.poll_ai(generation, future))
            return
        try:
            move, stats = future.result()
            if move is None:
                raise ValueError("AI returned no move")
            self.state.apply(move)
        except Exception as error:
            self.status.config(text=f"AI Error: {error}", fg="#F87171")
            return
        self.nodes_label.config(text=f"Nodes searched: {stats['nodes']}")
        self.pruned_label.config(text=f"Nodes pruned: {stats['pruned']}")
        self.time_label.config(text=f"Search time: {stats['time']:.3f} s")
        self.refresh_game()
        self.schedule_ai()

    def new_game(self):
        self.generation += 1
        self.board_size = self.size_choice.get()
        self.cell_size = 576 // (self.board_size - 1)
        self.state = GameState(self.board_size)
        self.board = self.state.board
        self.active_mode = self.game_mode.get()
        self.nodes_label.config(text="Nodes searched: --")
        self.pruned_label.config(text="Nodes pruned: --")
        self.time_label.config(text="Search time: --")
        self.refresh_game()
        self.schedule_ai()

    def close(self):
        self.executor.shutdown(wait=False, cancel_futures=True)
        self.root.destroy()
