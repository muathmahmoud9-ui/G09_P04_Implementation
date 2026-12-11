
import csv
import time
import random
from pathlib import Path
from match import make_ai, play_match
from players import random_move, greedy_move
from game import GameState, WHITE
from search import best_move


def run_match_experiments():
    """Compare search algorithms against baseline players."""
    random.seed(42)

    sizes = [9, 13, 19]
    depth = 2
    games = 10

    algorithms = [
        ("Minimax", make_ai(depth, False)),
        ("Alpha-Beta", make_ai(depth, True))
    ]

    opponents = [
        ("Random", random_move),
        ("Greedy", greedy_move)
    ]

    folder = Path(__file__).resolve().parent.parent / "data"
    folder.mkdir(exist_ok=True)

    output = folder / "win_rate_results.csv"

    fields = [
        "board_size",
        "algorithm",
        "opponent",
        "depth",
        "games",
        "wins",
        "losses",
        "draws",
        "win_rate",
        "time_seconds"
    ]

    with open(output, "w", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=fields)
        writer.writeheader()

        for size in sizes:
            for name, player in algorithms:
                for opponent_name, opponent in opponents:

                    print(
                        f"Running {name} vs {opponent_name} "
                        f"on {size}x{size}...",
                        flush=True
                    )

                    random.seed(42)
                    start = time.perf_counter()

                    result = play_match(
                        player,
                        opponent,
                        games,
                        size
                    )

                    elapsed = time.perf_counter() - start
                    wins = result["a_wins"]
                    losses = result["b_wins"]
                    draws = result["draws"]

                    win_rate = wins / games * 100

                    writer.writerow({
                        "board_size": size,
                        "algorithm": name,
                        "opponent": opponent_name,
                        "depth": depth,
                        "games": games,
                        "wins": wins,
                        "losses": losses,
                        "draws": draws,
                        "win_rate": win_rate,
                        "time_seconds": round(elapsed, 6)
                    })

                    file.flush()

                    print(
                        f"Wins: {wins} | "
                        f"Losses: {losses} | "
                        f"Draws: {draws} | "
                        f"Win Rate: {win_rate}% | "
                        f"Time: {elapsed:.3f}s"
                    )

    print("\nAll matches completed.")
    print(f"Results saved to: {output}")


def play_opening_game(opening, depth_a, alpha_a, depth_b, alpha_b, a_white):
    """Play from a shared opening and count search timeouts."""
    state = opening.copy()
    timeouts = 0
    start = time.perf_counter()
    for turn in range(state.size * state.size):
        if state.is_terminal():
            break
        if (state.player == WHITE) == a_white:
            move, stats = best_move(state, depth_a, alpha_a, 2)
        else:
            move, stats = best_move(state, depth_b, alpha_b, 2)
        if stats["timed_out"]:
            timeouts += 1
        state.apply(move)
    winner = state.winner()
    reason = "terminal"
    if winner is None:
        winner = 0
        reason = "move_limit"
    if winner == 0:
        result = "draw"
    elif (winner == WHITE) == a_white:
        result = "A"
    else:
        result = "B"
    return result, timeouts, time.perf_counter() - start, reason


def run_head_to_head(games=10, size=9):
    """Compare players using paired random openings and alternating colors."""
    configurations = [
        ("Minimax", 1, False, "Minimax", 3, False),
        ("Alpha-Beta", 1, True, "Alpha-Beta", 3, True),
        ("Minimax", 2, False, "Alpha-Beta", 2, True)
    ]
    folder = Path(__file__).resolve().parent.parent / "data"
    folder.mkdir(exist_ok=True)
    fields = ["board_size", "algorithm_a", "depth_a", "algorithm_b", "depth_b",
              "game", "a_color", "opening_seed", "winner", "timeouts", "time_seconds", "end_reason"]
    summary_fields = ["board_size", "algorithm_a", "depth_a", "algorithm_b", "depth_b",
                      "games", "a_wins", "b_wins", "draws", "a_win_rate", "b_win_rate",
                      "timeouts", "time_seconds"]
    with open(folder / "head_to_head_results.csv", "w", newline="") as file:
        with open(folder / "head_to_head_summary.csv", "w", newline="") as summary:
            writer = csv.writer(file)
            totals = csv.writer(summary)
            writer.writerow(fields)
            totals.writerow(summary_fields)
            for name_a, depth_a, alpha_a, name_b, depth_b, alpha_b in configurations:
                wins_a = 0
                wins_b = 0
                draws = 0
                total_timeouts = 0
                total_time = 0
                for i in range(games):
                    seed = 42 + i // 2
                    random.seed(seed)
                    opening = GameState(size)
                    for turn in range(4):
                        opening.apply(random.choice(opening.get_moves()))
                    a_white = i % 2 == 0
                    color = "White"
                    if not a_white:
                        color = "Black"
                    result, timeouts, elapsed, reason = play_opening_game(
                        opening, depth_a, alpha_a, depth_b, alpha_b, a_white)
                    if result == "A":
                        wins_a += 1
                    elif result == "B":
                        wins_b += 1
                    else:
                        draws += 1
                    total_timeouts += timeouts
                    total_time += elapsed
                    writer.writerow([size, name_a, depth_a, name_b, depth_b, i + 1,
                                     color, seed, result, timeouts, round(elapsed, 6), reason])
                    file.flush()
                    print(f"{name_a} D{depth_a} vs {name_b} D{depth_b}: game {i+1}/{games}, winner {result}", flush=True)
                totals.writerow([size, name_a, depth_a, name_b, depth_b, games,
                                 wins_a, wins_b, draws, wins_a / games * 100,
                                 wins_b / games * 100, total_timeouts, round(total_time, 6)])
                summary.flush()


if __name__ == "__main__":
    run_match_experiments()
    run_head_to_head()
