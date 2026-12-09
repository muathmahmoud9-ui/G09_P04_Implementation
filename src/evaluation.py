"""Heuristic evaluation for Pente: line patterns plus capture difference."""
from game import EMPTY, WHITE, BLACK, LINE_DIRS

# Weights can be changed (the GUI will let the user set them).
WEIGHTS = {
    "two_open": 10, "three_open": 100, "four_open": 5000,
    "two_half": 2, "three_half": 20, "four_half": 500,
    "five": 100000,
    "capture": 150,        # value of each captured stone
}


def _pattern_value(length, open_ends):
    """Score for one run of stones, by its length and number of open ends."""
    if length >= 5:
        return WEIGHTS["five"]
    if open_ends == 0 or length < 2:
        return 0
    kind = {2: "two", 3: "three", 4: "four"}[length]
    if open_ends == 2:
        suffix = "open"
    else:
        suffix = "half"
    return WEIGHTS[kind + "_" + suffix]


def _line_score(state, colour):
    """Total pattern score of all runs of `colour` on the board."""
    board, size = state.board, state.size
    total = 0
    for r in range(size):
        for c in range(size):
            if board[r][c] != colour:
                continue
            for dr, dc in LINE_DIRS:
                pr, pc = r - dr, c - dc
                if state.in_bounds(pr, pc) and board[pr][pc] == colour:
                    continue                       # not the start of the run
                length, nr, nc = 0, r, c
                while state.in_bounds(nr, nc) and board[nr][nc] == colour:
                    length += 1
                    nr += dr
                    nc += dc
                open_ends = 0
                if state.in_bounds(pr, pc) and board[pr][pc] == EMPTY:
                    open_ends += 1
                if state.in_bounds(nr, nc) and board[nr][nc] == EMPTY:
                    open_ends += 1
                total += _pattern_value(length, open_ends)
    return total


def evaluate(state, player):
    """Score the position from `player`'s point of view (higher is better)."""
    if player == WHITE:
        opp = BLACK
    else:
        opp = WHITE
    score = _line_score(state, player) - _line_score(state, opp)
    score += WEIGHTS["capture"] * (state.captures[player] - state.captures[opp])
    return score