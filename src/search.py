"""Minimax and alpha-beta search for Pente."""
import time

WIN_SCORE = 1_000_000

try:
    from evaluation import evaluate
except ImportError:          # evaluation.py is not ready yet: dummy for testing
    def evaluate(state, player):
        return 0

USE_MOVE_ORDERING = True


def get_ordered_moves(state):
    """Candidate moves, best-looking first (if USE_MOVE_ORDERING is on).
    Each move is scored by the evaluation after playing it."""
    moves = state.get_moves()
    if not USE_MOVE_ORDERING:
        return moves
    mover = state.player
    scored = []
    for move in moves:
        record = state.apply(move)
        if state.is_terminal() and state.winner() == mover:
            score = WIN_SCORE
        else:
            score = evaluate(state, mover)
        state.undo(record)
        scored.append((score, move))
    scored.sort(key=lambda pair: pair[0], reverse=True)
    return [move for score, move in scored]



def minimax(state, depth, maximizing, player, stats):
    """Plain minimax. Returns the value of state from player's point of view.
    stats["nodes"] counts every position visited."""
    stats["nodes"] += 1

    if state.is_terminal():
        w = state.winner()
        if w == 0:
            return 0
        # Prefer faster wins (larger depth left) and slower losses.
        return WIN_SCORE + depth if w == player else -WIN_SCORE - depth
    if depth == 0:
        return evaluate(state, player)

    if maximizing:
        best = float("-inf")
        for move in state.get_moves():
            record = state.apply(move)
            best = max(best, minimax(state, depth - 1, False, player, stats))
            state.undo(record)
        return best
    else:
        best = float("inf")
        for move in state.get_moves():
            record = state.apply(move)
            best = min(best, minimax(state, depth - 1, True, player, stats))
            state.undo(record)
        return best

def alphabeta(state, depth, alpha, beta, maximizing, player, stats):
    """Minimax with alpha-beta pruning. Same value as minimax, fewer nodes.
    stats["pruned"] counts the sibling moves skipped by cut-offs."""
    stats["nodes"] += 1

    if state.is_terminal():
        w = state.winner()
        if w == 0:
            return 0
        return WIN_SCORE + depth if w == player else -WIN_SCORE - depth
    if depth == 0:
        return evaluate(state, player)

    moves = get_ordered_moves(state)
    if maximizing:
        best = float("-inf")
        for i, move in enumerate(moves):
            record = state.apply(move)
            best = max(best, alphabeta(state, depth - 1, alpha, beta, False, player, stats))
            state.undo(record)
            alpha = max(alpha, best)
            if alpha >= beta:                       # beta cut-off
                stats["pruned"] += len(moves) - i - 1
                break
        return best
    else:
        best = float("inf")
        for i, move in enumerate(moves):
            record = state.apply(move)
            best = min(best, alphabeta(state, depth - 1, alpha, beta, True, player, stats))
            state.undo(record)
            beta = min(beta, best)
            if alpha >= beta:                       # alpha cut-off
                stats["pruned"] += len(moves) - i - 1
                break
        return best
def best_move(state, depth, use_alphabeta=True, time_limit=None):
    """Return (move, stats) for the player to move in state."""
    stats = {"nodes": 0, "pruned": 0, "time": 0.0}
    start = time.time()
    player = state.player
    best_value, chosen = float("-inf"), None
    alpha, beta = float("-inf"), float("inf")
    for move in get_ordered_moves(state):
        record = state.apply(move)
        if use_alphabeta:
            value = alphabeta(state, depth - 1, alpha, beta, False, player, stats)
            alpha = max(alpha, value)
        else:
            value = minimax(state, depth - 1, False, player, stats)
        state.undo(record)
        if value > best_value:
            best_value, chosen = value, move
    stats["time"] = time.time() - start
    return chosen, stats
