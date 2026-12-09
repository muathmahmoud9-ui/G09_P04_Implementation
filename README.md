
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
- Minimax and Alpha-Beta Pruning.
- Random and Greedy AI players for match experiments.
- Adjustable heuristic weights.
- Search statistics: nodes, pruned branches, and execution time.
- Side-by-side algorithm comparison.
- Multiple AI matches.
- Match progress and cancellation.
- CSV results export.

## Requirements

- Python 3.12 or a compatible newer version.
- Tkinter.
- No external Python packages are required for the core application.

## How to Run

Open the project folder in a terminal and run:

    python src/main.py

Alternatively, on Windows:

    py -3.12 src/main.py

## How to Use

1. Select the game mode.
2. Select the board size.
3. Choose the search depth.
4. Enable or disable Alpha-Beta Pruning.
5. Click New Game.
6. Click a board intersection to place a stone.
7. Use Compare Algorithms to compare search performance.
8. Use Run AI Matches to run multiple matches.
9. Export match results using Export CSV.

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
    |   |-- test_game.py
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
- Search time limits are not implemented in the current search module.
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
