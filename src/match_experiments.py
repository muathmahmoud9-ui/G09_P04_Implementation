
import csv
import time
import random
from pathlib import Path
from match import make_ai, play_match
from players import random_move, greedy_move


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


if __name__ == "__main__":
    run_match_experiments()
