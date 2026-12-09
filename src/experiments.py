
import csv
import time
import tracemalloc
from pathlib import Path
from game import GameState
from search import best_move


def create_test_state(size):
    """Create the same relative board position for each size."""
    state = GameState(size)
    mid = size // 2

    moves = [
        (mid, mid),
        (mid, mid + 1),
        (mid + 1, mid),
        (mid - 1, mid + 1)
    ]

    for move in moves:
        state.apply(move)

    return state


def measure_search(state, depth, use_alphabeta):
    """Measure search time, nodes and peak Python memory."""
    tracemalloc.start()

    try:
        start = time.perf_counter()

        move, stats = best_move(
            state.copy(),
            depth,
            use_alphabeta
        )

        elapsed = time.perf_counter() - start
        current, peak = tracemalloc.get_traced_memory()

    finally:
        tracemalloc.stop()

    return {
        "best_move": move,
        "time_seconds": round(elapsed, 6),
        "memory_kb": round(peak / 1024, 3),
        "nodes": stats["nodes"],
        "pruned": stats["pruned"]
    }


def run_experiments():
    """Compare both search algorithms and export the results."""
    sizes = [9, 13, 19]
    depths = [1, 2, 3]
    repetitions = 3

    algorithms = [
        ("Minimax", False),
        ("Alpha-Beta", True)
    ]

    data_folder = Path(__file__).resolve().parent.parent / "data"
    data_folder.mkdir(exist_ok=True)

    output_file = data_folder / "search_results.csv"

    fields = [
        "board_size",
        "depth",
        "algorithm",
        "run",
        "best_move",
        "time_seconds",
        "memory_kb",
        "nodes",
        "pruned"
    ]

    total = len(sizes) * len(depths) * len(algorithms) * repetitions
    completed = 0

    with open(output_file, "w", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=fields)
        writer.writeheader()

        for size in sizes:
            state = create_test_state(size)

            for depth in depths:
                for run in range(1, repetitions + 1):
                    for name, enabled in algorithms:

                        result = measure_search(
                            state,
                            depth,
                            enabled
                        )

                        row = {
                            "board_size": size,
                            "depth": depth,
                            "algorithm": name,
                            "run": run
                        }

                        row.update(result)
                        writer.writerow(row)
                        file.flush()

                        completed += 1

                        print(
                            f"[{completed}/{total}] "
                            f"Board: {size}x{size} | "
                            f"Depth: {depth} | "
                            f"{name} | "
                            f"Time: {result['time_seconds']} s | "
                            f"Nodes: {result['nodes']} | "
                            f"Memory: {result['memory_kb']} KB"
                        )

    print("\nExperiments completed.")
    print(f"Results saved to: {output_file}")


if __name__ == "__main__":
    run_experiments()
