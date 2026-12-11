import csv
import statistics
import matplotlib.pyplot as plt
from pathlib import Path


data = Path(__file__).resolve().parent.parent / 'data'
graphs = data / 'graphs'
algorithms = ['Minimax', 'Alpha-Beta', 'Alpha-Beta without ordering']
sizes = [9, 13, 19]
depths = [1, 2, 3]


def read_rows(name):
    """Read an experiment CSV file."""
    with open(data / name, newline='') as file:
        return list(csv.DictReader(file))


def completed(row):
    """Check whether a search finished before its time limit."""
    return row.get('timed_out', 'False').lower() not in ['true', '1']


def get_rows(results, size, depth, algorithm):
    """Collect rows for one experimental configuration."""
    rows = []
    for row in results:
        if int(row['board_size']) == size and int(row['depth']) == depth and row['algorithm'] == algorithm:
            rows.append(row)
    return rows


def get_values(rows, metric):
    """Collect measurements from completed searches only."""
    values = []
    for row in rows:
        if completed(row):
            values.append(float(row[metric]))
    return values


def generate_statistics(results):
    """Save descriptive statistics and timeout counts."""
    with open(data / 'final_statistics.csv', 'w', newline='') as file:
        writer = csv.writer(file)
        writer.writerow(['Board Size', 'Depth', 'Algorithm', 'Metric', 'Runs', 'Completed', 'Timeouts', 'Mean', 'Median', 'Standard Deviation', 'Best', 'Worst'])
        for size in sizes:
            for depth in range(1, 6):
                for algorithm in algorithms:
                    rows = get_rows(results, size, depth, algorithm)
                    if not rows:
                        continue
                    for metric in ['time_seconds', 'memory_kb', 'nodes', 'pruned']:
                        values = get_values(rows, metric)
                        summary = ['', '', '', '', '']
                        if values:
                            deviation = ''
                            if len(values) > 1:
                                deviation = round(statistics.stdev(values), 6)
                            summary = [round(statistics.mean(values), 6), round(statistics.median(values), 6), deviation, min(values), max(values)]
                        writer.writerow([size, depth, algorithm, metric, len(rows), len(values), len(rows)-len(values)] + summary)


def save_graph(filename):
    """Save a graph at report-ready resolution."""
    plt.tight_layout()
    plt.savefig(graphs / filename, dpi=300)
    plt.close()


def generate_search_graph(results, metric, title, ylabel, filename):
    """Compare completed searches across board sizes."""
    for depth in depths:
        plt.figure(figsize=(9, 5))
        for algorithm in algorithms:
            averages = []
            for size in sizes:
                values = get_values(get_rows(results, size, depth, algorithm), metric)
                average = float('nan')
                if values:
                    average = statistics.mean(values)
                averages.append(average)
            plt.plot(sizes, averages, marker='o', label=algorithm)
        plt.title(f'{title} - Depth {depth}')
        plt.xlabel('Board size')
        plt.ylabel(ylabel)
        plt.xticks(sizes, ['9x9', '13x13', '19x19'])
        plt.legend()
        plt.grid(alpha=0.3)
        save_graph(f'{filename}_depth_{depth}.png')


def generate_scalability(results, extra):
    """Plot depth growth, marking timeouts separately from completed runs."""
    for size in sizes:
        plt.figure(figsize=(9, 5))
        for algorithm in algorithms:
            times = []
            for depth in range(1, 6):
                rows = get_rows(results + extra, size, depth, algorithm)
                values = get_values(rows, 'time_seconds')
                average = float('nan')
                if values:
                    average = statistics.mean(values)
                times.append(average)
            line, = plt.plot(range(1, 6), times, marker='o', label=algorithm)
            for row in results + extra:
                if int(row['board_size']) == size and row['algorithm'] == algorithm and not completed(row):
                    plt.scatter(int(row['depth']), float(row['time_seconds']), marker='x', color=line.get_color(), s=70)
        plt.title(f'Scalability - {size}x{size} (x = timeout; gaps = no completed run)')
        plt.xlabel('Search depth')
        plt.ylabel('Elapsed seconds (log scale)')
        plt.yscale('log')
        plt.xticks(range(1, 6))
        plt.legend()
        plt.grid(alpha=0.3)
        save_graph(f'scalability_{size}.png')


def generate_completion(results, extra):
    """Show completed and timed-out runs for each configuration."""
    labels = []
    finished = []
    timeouts = []
    for size in sizes:
        for depth in range(1, 6):
            for algorithm in algorithms:
                rows = get_rows(results + extra, size, depth, algorithm)
                if not rows:
                    continue
                count = 0
                for row in rows:
                    if completed(row):
                        count += 1
                short = algorithm.replace('Alpha-Beta without ordering', 'AB no order').replace('Alpha-Beta', 'AB')
                labels.append(f'{size} D{depth} {short}')
                finished.append(count)
                timeouts.append(len(rows)-count)
    x = list(range(len(labels)))
    plt.figure(figsize=(18, 7))
    plt.bar(x, finished, label='Completed')
    plt.bar(x, timeouts, bottom=finished, label='Timed out')
    plt.xticks(x, labels, rotation=90)
    plt.ylabel('Number of runs')
    plt.title('Search completion by configuration')
    plt.legend()
    save_graph('search_completion.png')


def generate_win_rate(matches):
    """Plot baseline win rates for both search algorithms."""
    labels = []
    for size in sizes:
        for opponent in ['Random', 'Greedy']:
            labels.append(f'{size}x{size}\n{opponent}')
    plt.figure(figsize=(10, 5))
    for algorithm, offset in [('Minimax', -0.18), ('Alpha-Beta', 0.18)]:
        values = []
        positions = []
        for size in sizes:
            for opponent in ['Random', 'Greedy']:
                value = float('nan')
                for row in matches:
                    if int(row['board_size']) == size and row['opponent'] == opponent and row['algorithm'] == algorithm:
                        value = float(row['win_rate'])
                positions.append(len(values) + offset)
                values.append(value)
        plt.bar(positions, values, width=0.36, label=algorithm)
    plt.xticks(range(len(labels)), labels)
    plt.ylabel('Win rate (%)')
    plt.ylim(0, 110)
    plt.legend()
    plt.title('Win rate against baseline players')
    save_graph('win_rate.png')


def generate_head_to_head(matches):
    """Plot wins for both players and draws as percentages."""
    labels = []
    a = []
    b = []
    draws = []
    for row in matches:
        labels.append(f"{row['algorithm_a']} D{row['depth_a']}\nvs {row['algorithm_b']} D{row['depth_b']}")
        a.append(float(row['a_win_rate']))
        b.append(float(row['b_win_rate']))
        draws.append(100 * int(row['draws']) / int(row['games']))
    x = list(range(len(labels)))
    bottom = []
    for i in x:
        bottom.append(a[i] + b[i])
    plt.figure(figsize=(10, 5))
    plt.bar(x, a, label='Player A wins')
    plt.bar(x, b, bottom=a, label='Player B wins')
    plt.bar(x, draws, bottom=bottom, label='Draws')
    plt.xticks(x, labels)
    plt.ylabel('Percentage of games')
    plt.title('Head-to-head solution quality')
    plt.legend()
    save_graph('head_to_head.png')


def main():
    """Generate report statistics and graphs from experiment outputs."""
    results = read_rows('search_results.csv')
    extra = read_rows('scalability_results.csv')
    matches = read_rows('win_rate_results.csv')
    head = read_rows('head_to_head_summary.csv')
    graphs.mkdir(exist_ok=True)
    generate_statistics(results + extra)
    generate_search_graph(results, 'time_seconds', 'Execution Time', 'Seconds', 'execution_time')
    generate_search_graph(results, 'memory_kb', 'Memory Usage', 'Peak traced memory (KiB)', 'memory_usage')
    generate_search_graph(results, 'nodes', 'Nodes Searched', 'Nodes', 'nodes_searched')
    generate_scalability(results, extra)
    generate_completion(results, extra)
    generate_win_rate(matches)
    generate_head_to_head(head)
    print('Statistics and 15 graphs generated successfully.')
    print(f'Graphs saved to: {graphs}')


if __name__ == '__main__':
    main()
