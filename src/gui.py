
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import csv
import time
from match import play_game
from evaluation import WEIGHTS
from threading import Event
from queue import Queue, Empty
from players import random_move, greedy_move
from game import GameState, WHITE, BLACK
from search import best_move
from concurrent.futures import ThreadPoolExecutor

class PenteGUI:
    """Manage the Pente game interface and AI tasks."""
    def __init__(self, root):
        """Initialize the game state, settings and interface."""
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
        self.time_limit = tk.StringVar(value="Unlimited")
        self.alpha_beta = tk.BooleanVar(value=True)

        self.comparison_window = None
        self.match_window = None
        self.match_cancel = Event()
        self.default_weights = dict(WEIGHTS)
        self.create_interface()
        self.draw_board()

    def create_interface(self):
        """Build the main game window and controls."""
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
        ).pack(fill="x", padx=20, pady=5)

        tk.Button(self.panel, text="Compare Algorithms", font=("Arial", 11, "bold"), bg="#3977C2", fg="white", command=self.open_comparison).pack(fill="x", padx=20, pady=2)

        tk.Button(self.panel, text="Run AI Matches", font=("Arial", 11, "bold"), bg="#3977C2", fg="white", command=self.open_matches).pack(fill="x", padx=20, pady=2)

        tk.Button(self.panel, text="Heuristic Weights", font=("Arial", 11, "bold"), bg="#3977C2", fg="white", command=self.open_weights).pack(fill="x", padx=20, pady=2)

    def open_weights(self):
        """Open the heuristic weight settings window."""
        window = tk.Toplevel(self.root)
        window.title("Heuristic Weights")
        window.configure(bg="#141B29")
        entries = {}
        for i, (key, value) in enumerate(WEIGHTS.items()):
            tk.Label(window, text=key.replace("_", " ").title(), bg="#141B29", fg="white").grid(row=i, column=0, padx=15, pady=5, sticky="w")
            entry = ttk.Entry(window)
            entry.insert(0, str(value))
            entry.grid(row=i, column=1, padx=15, pady=5)
            entries[key] = entry

        def apply():
            """Validate and apply the entered heuristic weights."""
            if self.future is not None and not self.future.done():
                messagebox.showwarning("Weights", "Wait for the current search or matches to finish.", parent=window)
                return
            try:
                values = {}
                for key, entry in entries.items():
                    value = int(entry.get())
                    if not 0 <= value <= 100000:
                        raise ValueError()
                    values[key] = value
            except ValueError:
                messagebox.showerror("Weights", "Enter whole numbers from 0 to 100000.", parent=window)
                return
            WEIGHTS.update(values)
            window.destroy()

        def reset():
            """Restore the default weights in the input fields."""
            for key, entry in entries.items():
                entry.delete(0, tk.END)
                entry.insert(0, str(self.default_weights[key]))

        tk.Button(window, text="Reset Defaults", command=reset).grid(row=len(entries), column=0, padx=10, pady=10)
        tk.Button(window, text="Apply", command=apply).grid(row=len(entries), column=1, padx=10, pady=10)

    def open_matches(self):
        """Open the AI match runner window."""
        if self.match_window is not None and self.match_window.winfo_exists():
            self.match_window.lift()
            return
        window = tk.Toplevel(self.root)
        self.match_window = window
        window.title("AI Match Runner")
        window.geometry("680x590")
        window.configure(bg="#141B29")
        tk.Label(window, text="AI MATCH RUNNER", font=("Arial", 20, "bold"), bg="#141B29", fg="white").pack(pady=12)
        settings = tk.Frame(window, bg="#202B3C", padx=15, pady=12)
        settings.pack(fill="x", padx=20)
        a = tk.StringVar(value="Alpha-Beta")
        b = tk.StringVar(value="Random")
        da = tk.IntVar(value=1)
        db = tk.IntVar(value=1)
        size = tk.IntVar(value=9)
        games = tk.IntVar(value=2)
        limit = tk.StringVar(value=self.time_limit.get())
        algorithms = ["Minimax", "Alpha-Beta", "Random", "Greedy"]
        for i, (label, var, values) in enumerate([
            ("Player A", a, algorithms), ("Depth A", da, [1, 2, 3]),
            ("Player B", b, algorithms), ("Depth B", db, [1, 2, 3]),
            ("Board Size", size, [9, 13, 19]), ("Games", games, [1, 2, 5, 10, 20]),
            ("Time / Move (s)", limit, ["Unlimited", "1", "3", "5", "10"]) ]):
            row, col = divmod(i, 2)
            tk.Label(settings, text=label, bg="#202B3C", fg="white").grid(row=row, column=col*2, padx=5, pady=6, sticky="w")
            ttk.Combobox(settings, textvariable=var, values=values, state="readonly", width=13).grid(row=row, column=col*2+1, padx=5, pady=6)
        result_label = tk.Label(window, text="A Wins: --     Draws: --     B Wins: --", font=("Arial", 15, "bold"), bg="#141B29", fg="#6EE7B7")
        result_label.pack(pady=18)
        status = tk.Label(window, text="Players alternate who starts. Depth applies to search players only.", bg="#141B29", fg="white", wraplength=630)
        status.pack(pady=5)
        saved = {}
        progress = ttk.Progressbar(window, mode="determinate")
        progress.pack(fill="x", padx=20, pady=5)
        updates = Queue()
        def close_matches():
            """Request match cancellation and close the window."""
            self.match_cancel.set()
            window.destroy()

        window.protocol("WM_DELETE_WINDOW", close_matches)

        def player(name, depth, seconds):
            """Create a player function for the selected algorithm."""
            if name == "Random":
                return random_move
            if name == "Greedy":
                return greedy_move
            def search_player(state):
                """Choose a move using the configured search."""
                move, stats = best_move(state, depth, name == "Alpha-Beta", seconds)
                return move
            return search_player

        def run():
            """Validate settings and start the match task."""
            if self.active_mode != "Human vs Human" or (self.future is not None and not self.future.done()):
                messagebox.showwarning("Matches", "Select Human vs Human, start a new game and wait for any search to finish.", parent=window)
                return
            config = {"player_a": a.get(), "depth_a": da.get(), "player_b": b.get(), "depth_b": db.get(), "board_size": size.get(), "games": games.get(), "time_limit_seconds": limit.get()}
            higher_depth = False
            for k, p in [("depth_a", "player_a"), ("depth_b", "player_b")]:
                if config[k] >= 2 and config[p] in ("Minimax", "Alpha-Beta"):
                    higher_depth = True
            if higher_depth:
                if not messagebox.askyesno("Matches", "Higher depths may take a long time. Continue?", parent=window):
                    return
            if self.future is not None and not self.future.done():
                messagebox.showwarning("Matches", "Wait for the current task to finish.", parent=window)
                return
            self.match_cancel = Event()
            cancel = self.match_cancel
            progress.config(maximum=config["games"], value=0)
            cancel_button.config(state="normal")
            saved.clear()
            run_button.config(state="disabled")
            export_button.config(state="disabled")
            status.config(text="Running matches... Please wait.")
            result_label.config(text="A Wins: --     Draws: --     B Wins: --")
            def work():
                """Play matches and collect results and progress updates."""
                start = time.perf_counter()
                seconds = self.parse_limit(config["time_limit_seconds"])
                pa = player(config["player_a"], config["depth_a"], seconds)
                pb = player(config["player_b"], config["depth_b"], seconds)
                result = {"a_wins": 0, "b_wins": 0, "draws": 0}
                completed = 0
                for i in range(config["games"]):
                    if cancel.is_set():
                        break
                    a_white = i % 2 == 0
                    if a_white:
                        white, black = pa, pb
                    else:
                        white, black = pb, pa
                    winner = play_game(white, black, config["board_size"])
                    if winner == 0:
                        key = "draws"
                    elif (winner == WHITE) == a_white:
                        key = "a_wins"
                    else:
                        key = "b_wins"
                    result[key] += 1
                    completed += 1
                    updates.put((completed, dict(result)))
                output = dict(config)
                output.update(result)
                output["completed_games"] = completed
                output["cancelled"] = completed < config["games"]
                output["time_seconds"] = round(time.perf_counter() - start, 4)
                for k, v in WEIGHTS.items():
                    output[f"weight_{k}"] = v
                return output
            future = self.executor.submit(work)
            self.future = future
            def poll():
                """Update match progress and display the completed results."""
                if not window.winfo_exists():
                    return
                try:
                    while True:
                        count, result = updates.get_nowait()
                        progress.config(value=count)
                        result_label.config(text=f"A Wins: {result['a_wins']}     Draws: {result['draws']}     B Wins: {result['b_wins']}")
                        if not cancel.is_set():
                            status.config(text=f"Completed {count} of {config['games']} games")
                except Empty:
                    pass
                if not future.done():
                    window.after(100, poll)
                    return
                run_button.config(state="normal")
                cancel_button.config(state="disabled")
                try:
                    saved.update(future.result())
                    result_label.config(text=f"A Wins: {saved['a_wins']}     Draws: {saved['draws']}     B Wins: {saved['b_wins']}")
                    status.config(text=f"Completed {saved['completed_games']} of {saved['games']} games in {saved['time_seconds']:.3f} s. Draws include move-limit games.")
                    export_button.config(state="normal")
                except Exception as error:
                    status.config(text=f"Error: {error}")
            poll()

        def export():
            """Save the match results to a CSV file."""
            if not saved:
                return
            path = filedialog.asksaveasfilename(parent=window, defaultextension=".csv", filetypes=[("CSV files", "*.csv")], initialfile="match_results.csv")
            if not path:
                return
            try:
                with open(path, "w", newline="", encoding="utf-8") as file:
                    writer = csv.DictWriter(file, fieldnames=list(saved))
                    writer.writeheader()
                    writer.writerow(saved)
                messagebox.showinfo("Export", "Results saved successfully.", parent=window)
            except OSError as error:
                messagebox.showerror("Export", str(error), parent=window)

        run_button = tk.Button(window, text="Run Matches", command=run, bg="#3977C2", fg="white", font=("Arial", 12, "bold"))
        run_button.pack(fill="x", padx=20, pady=8)
        def stop():
            """Request cancellation after the current game."""
            self.match_cancel.set()
            status.config(text="Stopping after the current game...")
            cancel_button.config(state="disabled")

        cancel_button = tk.Button(window, text="Cancel", command=stop, state="disabled")
        cancel_button.pack(fill="x", padx=20, pady=3)
        export_button = tk.Button(window, text="Export CSV", command=export, state="disabled", bg="#3977C2", fg="white", font=("Arial", 12, "bold"))
        export_button.pack(fill="x", padx=20, pady=5)

    def open_comparison(self):
        """Open the side-by-side algorithm comparison window."""
        if self.comparison_window is not None and self.comparison_window.winfo_exists():
            self.comparison_window.lift()
            return
        window = tk.Toplevel(self.root)
        self.comparison_window = window
        window.title("Algorithm Comparison")
        window.geometry("680x390")
        window.configure(bg="#141B29")
        tk.Label(window, text="ALGORITHM COMPARISON", font=("Arial", 20, "bold"), bg="#141B29", fg="white").pack(pady=12)
        info = tk.Label(window, text="Compare both algorithms on the current board", bg="#141B29", fg="white")
        info.pack()
        cards = tk.Frame(window, bg="#141B29")
        cards.pack(fill="x", padx=16, pady=12)
        labels = []
        for name in ("MINIMAX", "ALPHA-BETA"):
            card = tk.Frame(cards, bg="#202B3C", padx=15, pady=12)
            card.pack(side="left", expand=True, fill="both", padx=5)
            tk.Label(card, text=name, font=("Arial", 14, "bold"), bg="#202B3C", fg="#6EE7B7").pack(anchor="w")
            label = tk.Label(card, text="Best Move: --\nNodes: --\nPruned: --\nTime: --", justify="left", bg="#202B3C", fg="white", font=("Arial", 12))
            label.pack(anchor="w", pady=8)
            labels.append(label)
        summary = tk.Label(window, text="Node reduction: -- | Speedup: --", bg="#141B29", fg="#6EE7B7", wraplength=640)
        summary.pack(pady=8)

        def run():
            """Validate the current position and start the comparison."""
            if self.state.is_terminal():
                messagebox.showwarning("Comparison", "Start a new game first.", parent=window)
                return
            if self.active_mode != "Human vs Human":
                messagebox.showwarning("Comparison", "Select Human vs Human and start a new game to compare a stable position.", parent=window)
                return
            if self.future is not None and not self.future.done():
                messagebox.showwarning("Comparison", "Wait for the current search to finish.", parent=window)
                return
            depth = self.depth.get()
            seconds = self.parse_limit(self.time_limit.get())
            if depth >= 3 and not messagebox.askyesno("Comparison", "Minimax at this depth may take a long time. Continue?", parent=window):
                return
            snapshot = self.state.copy()
            info.config(text=f"Board: {snapshot.size} x {snapshot.size} | Depth: {depth} | Stones: {snapshot.stones}")
            button.config(state="disabled")
            summary.config(text="Running comparison...")
            for label in labels:
                label.config(text="Searching...")
            def compare():
                """Run both searches on copies of the same position."""
                return (best_move(snapshot.copy(), depth, False, seconds), best_move(snapshot.copy(), depth, True, seconds))
            future = self.executor.submit(compare)
            self.future = future
            def poll():
                """Display the comparison results when the task finishes."""
                if not window.winfo_exists():
                    return
                if not future.done():
                    window.after(100, poll)
                    return
                button.config(state="normal")
                try:
                    results = future.result()
                    for label, (move, stats) in zip(labels, results):
                        label.config(text=f"Best Move: {move}\nNodes: {stats['nodes']}\nPruned: {stats['pruned']}\nTime: {stats['time']:.4f} s")
                    a, b = results[0][1], results[1][1]
                    reduction = 100 * (1 - b['nodes'] / a['nodes']) if a['nodes'] else 0
                    speedup = f"{a['time'] / b['time']:.2f}x" if b['time'] > 0 else "N/A"
                    summary.config(text="Time limit reached; incomplete search comparison." if a.get("timed_out") or b.get("timed_out") else f"Node reduction: {reduction:.1f}% | Speedup: {speedup}")
                except Exception as error:
                    summary.config(text=f"Error: {error}")
            poll()
        button = tk.Button(window, text="Run Comparison", command=run, bg="#3977C2", fg="white", font=("Arial", 12, "bold"))
        button.pack(fill="x", padx=22, pady=8)

    def create_label(self, text, size=11, bold=False):
        """Create and pack a label in the settings panel."""
        if bold:
            font_style = "bold"
        else:
            font_style = "normal"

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

    @staticmethod
    def parse_limit(value):
        """Convert the selected time limit into seconds."""
        if value == "Unlimited":
            return None
        return float(value)

    def create_settings(self):
        """Create the game mode and search settings controls."""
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
        depth_box.pack(fill="x", padx=20, pady=2)
        limit_row = tk.Frame(self.panel, bg="#202B3C")
        limit_row.pack(fill="x", padx=20, pady=2)
        tk.Label(limit_row, text="Time / Move (s)", bg="#202B3C", fg="white").pack(side="left")
        ttk.Combobox(limit_row, textvariable=self.time_limit, values=["Unlimited", "1", "3", "5", "10"], state="readonly", width=11).pack(side="right")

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
            fill="x", padx=20, pady=5
        )

    def create_capture_panel(self):
        """Create the captured-pair counters."""
        self.create_label("CAPTURED PAIRS", 15, True)

        self.white_captures = self.create_label(
            "White: 0 / 5"
        )

        self.black_captures = self.create_label(
            "Black: 0 / 5"
        )

        ttk.Separator(self.panel).pack(
            fill="x", padx=20, pady=5
        )

    def create_statistics(self):
        """Create the AI search statistics labels."""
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
        """Redraw the board grid and all placed stones."""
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
        """Draw a stone at the given board position."""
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
        """Handle a human move and report invalid positions."""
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
        """Refresh the board, capture counters and game status."""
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
            if self.state.player == WHITE:
                text = "White's Turn"
            else:
                text = "Black's Turn"
        self.status.config(text=text, fg="#6EE7B7")

    def is_ai_turn(self):
        """Check whether the current turn belongs to an AI player."""
        return self.active_mode == "AI vs AI" or (
            self.active_mode == "Human vs AI" and self.state.player == BLACK
        )

    def schedule_ai(self):
        """Schedule an AI move if the game is still active."""
        if self.state.is_terminal() or not self.is_ai_turn():
            return
        generation = self.generation
        self.root.after(150, self.ai_move, generation)

    def ai_move(self, generation):
        """Start a background search for the current AI turn."""
        if generation != self.generation or self.state.is_terminal() or not self.is_ai_turn():
            return
        if self.future is not None and not self.future.done():
            self.root.after(100, self.ai_move, generation)
            return
        self.status.config(text="AI is thinking...")
        self.future = self.executor.submit(best_move, self.state.copy(), self.depth.get(), self.alpha_beta.get(), self.parse_limit(self.time_limit.get()))
        self.poll_ai(generation, self.future)

    def poll_ai(self, generation, future):
        """Wait for the AI result and apply the selected move."""
        if generation != self.generation:
            return
        if not future.done():
            self.root.after(100, self.poll_ai, generation, future)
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
        time_text = f"Search time: {stats['time']:.3f} s"
        if stats.get("timed_out"):
            time_text += " (limit)"
        self.time_label.config(text=time_text)
        self.refresh_game()
        self.schedule_ai()

    def new_game(self):
        """Reset the game using the selected settings."""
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
        """Cancel matches, shut down the executor and close the window."""
        self.match_cancel.set()
        self.executor.shutdown(wait=False, cancel_futures=True)
        self.root.destroy()
