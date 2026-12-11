
import csv
import time
import tracemalloc
from pathlib import Path
from game import GameState
import search
from statistics import mean, median, stdev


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


def measure_search(state, depth, use_alphabeta, ordering, time_limit):
    """Measure elapsed time, peak Python memory and search statistics."""
    old_ordering = search.USE_MOVE_ORDERING
    search.USE_MOVE_ORDERING = ordering
    tracemalloc.start()
    try:
        start = time.perf_counter()
        move, stats = search.best_move(state.copy(), depth, use_alphabeta, time_limit)
        elapsed = time.perf_counter() - start
        current, peak = tracemalloc.get_traced_memory()
    finally:
        tracemalloc.stop()
        search.USE_MOVE_ORDERING = old_ordering
    return {
        "best_move": move,
        "time_seconds": round(elapsed, 6),
        "memory_kb": round(peak / 1024, 3),
        "nodes": stats["nodes"],
        "pruned": stats["pruned"],
        "timed_out": stats["timed_out"]
    }


def run_cases(cases, output_file, time_limit):
    """Run the requested cases and save each measurement immediately."""
    fields = ["board_size", "depth", "algorithm", "run", "best_move",
              "time_seconds", "memory_kb", "nodes", "pruned", "timed_out",
              "time_limit_seconds"]
    rows = []
    with open(output_file, "w", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=fields)
        writer.writeheader()
        for size, depth, name, enabled, ordering, run in cases:
            result = measure_search(create_test_state(size), depth, enabled, ordering, time_limit)
            row = {"board_size": size, "depth": depth, "algorithm": name,
                   "run": run, "time_limit_seconds": time_limit}
            row.update(result)
            rows.append(row)
            writer.writerow(row)
            file.flush()
            print(f"[{len(rows)}/{len(cases)}] {size}x{size} | Depth {depth} | {name} | "
                  f"{result['time_seconds']} s | Timeout: {result['timed_out']}", flush=True)
    return rows


def save_summary(rows, output_file):
    """Summarize completed searches separately from timed-out searches."""
    groups = {}
    for row in rows:
        key = (row["board_size"], row["depth"], row["algorithm"])
        if key not in groups:
            groups[key] = []
        groups[key].append(row)
    fields = ["board_size", "depth", "algorithm", "runs", "completed", "timeouts",
              "mean_time_seconds", "median_time_seconds", "std_time_seconds",
              "best_time_seconds", "worst_time_seconds", "mean_memory_kib"]
    with open(output_file, "w", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=fields)
        writer.writeheader()
        for key, group in groups.items():
            times = []
            memory = []
            for row in group:
                if not row["timed_out"]:
                    times.append(row["time_seconds"])
                    memory.append(row["memory_kb"])
            result = dict(zip(fields[:3], key))
            result.update({"runs": len(group), "completed": len(times), "timeouts": len(group)-len(times)})
            if times:
                result.update({"mean_time_seconds": mean(times), "median_time_seconds": median(times),
                               "best_time_seconds": min(times), "worst_time_seconds": max(times),
                               "mean_memory_kib": mean(memory)})
            if len(times) > 1:
                result["std_time_seconds"] = stdev(times)
            writer.writerow(result)


def run_experiments():
    """Run regular and scalability experiments on the same board positions."""
    sizes = [9, 13, 19]
    algorithms = [("Minimax", False, True), ("Alpha-Beta", True, True),
                  ("Alpha-Beta without ordering", True, False)]
    data_folder = Path(__file__).resolve().parent.parent / "data"
    data_folder.mkdir(exist_ok=True)
    cases = []
    for size in sizes:
        for depth in [1, 2, 3]:
            for run in range(1, 11):
                for name, enabled, ordering in algorithms:
                    cases.append((size, depth, name, enabled, ordering, run))
    rows = run_cases(cases, data_folder / "search_results.csv", 120)
    save_summary(rows, data_folder / "search_summary.csv")
    cases = [(9, 4, "Minimax", False, True, 1)]
    for size in sizes:
        for depth in [4, 5]:
            for name, enabled, ordering in algorithms:
                if enabled:
                    cases.append((size, depth, name, enabled, ordering, 1))
    rows = run_cases(cases, data_folder / "scalability_results.csv", 120)
    save_summary(rows, data_folder / "scalability_summary.csv")


if __name__ == "__main__":
    run_experiments()
