
import csv
import statistics
import matplotlib.pyplot as plt
from pathlib import Path

data = Path(__file__).resolve().parent.parent / "data"
graphs = data / "graphs"
graphs.mkdir(exist_ok=True)

with open(data / "search_results.csv") as file:
    results = list(csv.DictReader(file))

with open(data / "win_rate_results.csv") as file:
    matches = list(csv.DictReader(file))

algorithms = ["Minimax", "Alpha-Beta"]
sizes = [9, 13, 19]
depths = [1, 2, 3]


def generate_statistics():
    """Calculate descriptive statistics for search experiments."""
    with open(data / "final_statistics.csv", "w", newline="") as file:
        writer = csv.writer(file)

        writer.writerow([
            "Board Size", "Depth", "Algorithm",
            "Metric", "Runs", "Mean", "Median",
            "Standard Deviation", "Best", "Worst"
        ])

        for size in sizes:
            for depth in depths:
                for algorithm in algorithms:
                    for metric in ["time_seconds", "memory_kb", "nodes"]:

                        values = [
                            float(r[metric])
                            for r in results
                            if int(r["board_size"]) == size
                            and int(r["depth"]) == depth
                            and r["algorithm"] == algorithm
                        ]

                        writer.writerow([
                            size,
                            depth,
                            algorithm,
                            metric,
                            len(values),
                            round(statistics.mean(values), 6),
                            round(statistics.median(values), 6),
                            round(statistics.stdev(values), 6),
                            min(values),
                            max(values)
                        ])


def generate_search_graph(metric, title, ylabel, filename):
    """Compare search performance across board sizes and depths."""
    for depth in depths:

        plt.figure(figsize=(8, 5))

        for algorithm in algorithms:
            averages = []

            for size in sizes:
                values = [
                    float(r[metric])
                    for r in results
                    if int(r["board_size"]) == size
                    and int(r["depth"]) == depth
                    and r["algorithm"] == algorithm
                ]

                averages.append(statistics.mean(values))

            plt.plot(
                sizes,
                averages,
                marker="o",
                label=algorithm
            )

        plt.title(f"{title} - Depth {depth}")
        plt.xlabel("Board Size")
        plt.ylabel(ylabel)
        plt.xticks(sizes, ["9x9", "13x13", "19x19"])
        plt.legend()
        plt.grid(alpha=0.3)
        plt.tight_layout()

        plt.savefig(
            graphs / f"{filename}_depth_{depth}.png",
            dpi=300
        )

        plt.close()


def generate_win_rate():
    """Plot win rates against baseline players."""
    labels = []
    minimax = []
    alpha_beta = []

    for size in sizes:
        for opponent in ["Random", "Greedy"]:

            labels.append(f"{size}x{size}\n{opponent}")

            for row in matches:
                if (
                    int(row["board_size"]) == size
                    and row["opponent"] == opponent
                ):
                    if row["algorithm"] == "Minimax":
                        minimax.append(float(row["win_rate"]))
                    else:
                        alpha_beta.append(float(row["win_rate"]))

    x = list(range(len(labels)))

    plt.figure(figsize=(10, 5))

    plt.bar(
        [i - 0.18 for i in x],
        minimax,
        width=0.36,
        label="Minimax"
    )

    plt.bar(
        [i + 0.18 for i in x],
        alpha_beta,
        width=0.36,
        label="Alpha-Beta"
    )

    plt.xticks(x, labels)
    plt.ylabel("Win Rate (%)")
    plt.title("AI Win Rate Against Baseline Players")
    plt.ylim(0, 110)
    plt.legend()
    plt.tight_layout()
    plt.savefig(graphs / "win_rate.png", dpi=300)
    plt.close()


generate_statistics()

generate_search_graph(
    "time_seconds",
    "Execution Time Comparison",
    "Time (seconds)",
    "execution_time"
)

generate_search_graph(
    "memory_kb",
    "Memory Usage Comparison",
    "Peak Traced Memory (KiB)",
    "memory_usage"
)

generate_search_graph(
    "nodes",
    "Nodes Searched Comparison",
    "Nodes",
    "nodes_searched"
)

generate_win_rate()

print("Statistics generated successfully.")
print("All 10 graphs generated successfully.")
print(f"Graphs saved to: {graphs}")
