# Intelligent Pente Player

## Project Information
- Project: 04
- Group: 09
- Language: Python
- GUI: Tkinter

## Project Description

This project implements an intelligent Pente game using Minimax,
Alpha-Beta Pruning, and a heuristic evaluation function.

The application allows users to play against another human or
an AI player and compare the performance of search algorithms.

## Game Rules

- White plays first.
- Players take turns placing stones on the board.
- Five or more consecutive stones win the game.
- Capturing five pairs of opponent stones wins the game.
- A full board without a winner results in a draw.

## Features

- Interactive graphical user interface.
- Human vs Human mode.
- Human vs AI mode.
- AI vs AI mode.
- Adjustable board sizes: 9x9, 13x13, and 19x19.
- Adjustable search depth.
- Optional per-move time limit (Unlimited, 1, 3, 5 or 10 seconds).
- Minimax and Alpha-Beta Pruning (with move ordering).
- Random and Greedy AI players for match experiments.
- Adjustable heuristic weights.
- Search statistics: nodes, pruned branches, and execution time.
- Side-by-side algorithm comparison.
- Multiple AI matches.
- Match progress and cancellation.
- CSV results export.

## Requirements

- Python 3.12 or a compatible newer version.
- Tkinter (included with the standard Python installer on Windows).
- No external Python packages are required to run the game.
- matplotlib 3.11.2 is needed only to regenerate the experiment graphs.
  Install it with: `pip install -r requirements.txt`

## How to Run

Open the project folder in a terminal and run:

    python src/main.py

On Windows the Python launcher also works:

    py src/main.py

## How to Use

1. Select the game mode.
2. Select the board size.
3. Choose the search depth and, optionally, a time limit per move.
4. Enable or disable Alpha-Beta Pruning.
5. Click New Game.
6. Click a board intersection to place a stone.
7. Use Compare Algorithms to compare search performance.
8. Use Run AI Matches to run multiple matches.
9. Export match results using Export CSV.

See UserManual.pdf for every GUI feature with screenshots.

## Reproducing the Experiments

Run these from the project folder (each takes roughly one to three minutes):

    python src/experiments.py
    python src/match_experiments.py
    python src/generate_graphs.py

The first two write search_results.csv and win_rate_results.csv to data/.
The third writes final_statistics.csv and the graphs to data/ and data/graphs/.

## Project Structure

    G09_P04_Implementation/
    |-- src/
    |   |-- main.py
    |   |-- gui.py
    |   |-- game.py
    |   |-- evaluation.py
    |   |-- search.py
    |   |-- players.py
    |   |-- match.py
    |   |-- experiments.py
    |   |-- match_experiments.py
    |   |-- generate_graphs.py
    |   |-- test_game.py
    |-- data/
    |   |-- search_results.csv
    |   |-- win_rate_results.csv
    |   |-- final_statistics.csv
    |   |-- graphs/
    |-- README.md
    |-- CONTRACT.md
    |-- requirements.txt
    |-- UserManual.pdf
    |-- .gitignore

## Testing

To run the game rule tests:

    python src/test_game.py

## Current Limitations

- High search depths may require long execution times.
- The time limit is cooperative: a search stops at its next check, so a
  move may finish slightly after the deadline.
- Match cancellation takes effect after the current game finishes.

## Team Contributions

### Moaz
- Game engine and game rules.
- Heuristic evaluation.
- Random and Greedy players.
- Unit testing and project management.

### Yousef
- Minimax algorithm.
- Alpha-Beta Pruning.
- Move ordering.
- Match runner and experiments.

### Ali
- Graphical user interface.
- AI settings and statistics.
- Algorithm comparison.
- Match runner interface and CSV export.
- Project documentation.