"""AI-vs-AI match runner for Pente."""
from game import GameState, WHITE, BLACK
from search import best_move


def make_ai(depth, use_alphabeta=True):
    """Return a player function that picks moves with search at depth."""
    def player(state):
        move, stats = best_move(state, depth, use_alphabeta)
        return move
    return player


def play_game(white_player, black_player, size=9, max_moves=None):
    """Play one game. Returns the winner: 1 (White), 2 (Black) or 0 (draw)."""
    state = GameState(size)
    limit = max_moves or size * size
    for turn in range(limit):
        if state.is_terminal():
            break
        mover = white_player if state.player == WHITE else black_player
        state.apply(mover(state))
    w = state.winner()
    return 0 if w is None else w


def play_match(player_a, player_b, n_games, size=9):
    """Play n_games, alternating who starts. Players are functions state -> move.
    Returns {"a_wins": int, "b_wins": int, "draws": int}."""
    result = {"a_wins": 0, "b_wins": 0, "draws": 0}
    for i in range(n_games):
        a_is_white = (i % 2 == 0)
        white, black = (player_a, player_b) if a_is_white else (player_b, player_a)
        w = play_game(white, black, size)
        if w == 0:
            result["draws"] += 1
        elif (w == WHITE) == a_is_white:
            result["a_wins"] += 1
        else:
            result["b_wins"] += 1
    return result
