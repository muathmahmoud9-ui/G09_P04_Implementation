"""Minimax and alpha-beta search for Pente."""
import time
import math

WIN_SCORE = 1_000_000

from evaluation import evaluate

USE_MOVE_ORDERING = True


class SearchTimeout(Exception):
    """Raised when the search deadline is reached."""


def check_time(deadline):
    """Stop search when its optional deadline expires."""
    if deadline is not None and time.perf_counter() >= deadline:
        raise SearchTimeout()


def move_score(pair):
    """Return the score used for sorting moves."""
    return pair[0]


def get_ordered_moves(state, deadline=None):
    """Candidate moves, best-looking first (if USE_MOVE_ORDERING is on).
    Each move is scored by the evaluation after playing it."""
    check_time(deadline)
    moves = state.get_moves()
    if not USE_MOVE_ORDERING:
        return moves
    mover = state.player
    scored = []
    for move in moves:
        check_time(deadline)
        record = state.apply(move)
        if state.is_terminal() and state.winner() == mover:
            score = WIN_SCORE
        else:
            score = evaluate(state, mover)
        state.undo(record)
        scored.append((score, move))
    scored.sort(key=move_score, reverse=True)
    ordered = []
    for score, move in scored:
        ordered.append(move)
    return ordered



def minimax(state, depth, maximizing, player, stats, deadline=None):
    """Plain minimax. Returns the value of state from player's point of view.
    stats["nodes"] counts every position visited."""
    check_time(deadline)
    stats["nodes"] += 1

    if state.is_terminal():
        w = state.winner()
        if w == 0:
            return 0
        # Prefer faster wins (larger depth left) and slower losses.
        if w == player:
            return WIN_SCORE + depth
        else:
            return -WIN_SCORE - depth
    if depth == 0:
        return evaluate(state, player)

    if maximizing:
        best = -math.inf
        for move in state.get_moves():
            record = state.apply(move)
            try:
                best = max(best, minimax(state, depth - 1, False, player, stats, deadline))
            finally:
                state.undo(record)
        return best
    else:
        best = math.inf
        for move in state.get_moves():
            record = state.apply(move)
            try:
                best = min(best, minimax(state, depth - 1, True, player, stats, deadline))
            finally:
                state.undo(record)
        return best

def alphabeta(state, depth, alpha, beta, maximizing, player, stats, deadline=None):
    """Minimax with alpha-beta pruning. Same value as minimax, fewer nodes.
    stats["pruned"] counts the sibling moves skipped by cut-offs."""
    check_time(deadline)
    stats["nodes"] += 1

    if state.is_terminal():
        w = state.winner()
        if w == 0:
            return 0
        if w == player:
            return WIN_SCORE + depth
        else:
            return -WIN_SCORE - depth
    if depth == 0:
        return evaluate(state, player)

    moves = get_ordered_moves(state, deadline)
    if maximizing:
        best = -math.inf
        for i, move in enumerate(moves):
            record = state.apply(move)
            try:
                best = max(best, alphabeta(state, depth - 1, alpha, beta, False, player, stats, deadline))
            finally:
                state.undo(record)
            alpha = max(alpha, best)
            if alpha >= beta:                       # beta cut-off
                stats["pruned"] += len(moves) - i - 1
                break
        return best
    else:
        best = math.inf
        for i, move in enumerate(moves):
            record = state.apply(move)
            try:
                best = min(best, alphabeta(state, depth - 1, alpha, beta, True, player, stats, deadline))
            finally:
                state.undo(record)
            beta = min(beta, best)
            if alpha >= beta:                       # alpha cut-off
                stats["pruned"] += len(moves) - i - 1
                break
        return best
def best_move(state, depth, use_alphabeta=True, time_limit=None):
    """Return a legal move and search statistics, respecting an optional deadline."""
    if depth < 1:
        raise ValueError("Depth must be at least 1")
    if time_limit is not None and time_limit <= 0:
        raise ValueError("Time limit must be positive")
    start = time.perf_counter()
    deadline = None
    if time_limit is not None:
        deadline = start + time_limit
    stats = {"nodes": 0, "pruned": 0, "time": 0.0, "timed_out": False}
    if state.is_terminal():
        return None, stats
    candidates = state.get_moves()
    chosen = None
    if candidates:
        chosen = candidates[0]
    player = state.player
    best_value = -math.inf
    alpha, beta = -math.inf, math.inf
    try:
        moves = get_ordered_moves(state, deadline)
        if moves:
            chosen = moves[0]
        for move in moves:
            check_time(deadline)
            record = state.apply(move)
            try:
                if use_alphabeta:
                    value = alphabeta(state, depth - 1, alpha, beta, False, player, stats, deadline)
                    alpha = max(alpha, value)
                else:
                    value = minimax(state, depth - 1, False, player, stats, deadline)
            finally:
                state.undo(record)
            if value > best_value:
                best_value, chosen = value, move
    except SearchTimeout:
        stats["timed_out"] = True
    stats["time"] = time.perf_counter() - start
    return chosen, stats
