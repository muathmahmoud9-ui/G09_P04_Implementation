"""Baseline Pente players used as opponents in the experiments."""
import random
import math

from evaluation import evaluate


def random_move(state):
    """Pick a uniformly random candidate move."""
    return random.choice(state.get_moves())


def greedy_move(state):
    """Pick the move with the best evaluation after one ply (no lookahead)."""
    player = state.player
    best_value = -math.inf
    best = None
    for move in state.get_moves():
        record = state.apply(move)
        if state.is_terminal() and state.winner() == player:
            state.undo(record)
            return move                      # an immediate win is always best
        value = evaluate(state, player)
        state.undo(record)
        if value > best_value:
            best_value, best = value, move
    return best