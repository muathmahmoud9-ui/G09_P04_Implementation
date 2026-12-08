# Pente Project: Interface Contract (Group 09)

Board: list of lists, board[row][col]. EMPTY = 0, WHITE = 1, BLACK = 2.
White moves first. A move is a tuple (row, col).
Default size is 19 (board size can be set, e.g. 9, 13, 19).
Win: 5+ in a row, OR 10 captured stones (5 pairs), OR full board = draw.

## game.py (Moaz)
class GameState:
    size            -> int
    board           -> list of lists
    player          -> whose turn it is (1 or 2)
    captures        -> dict {1: stones captured by White, 2: stones captured by Black}
    GameState(size=19)              -> new empty game
    get_moves()                     -> list of legal (row, col), candidates near stones
    apply(move)                     -> record (places stone, removes captured pairs, switches player)
    undo(record)                    -> restores the exact previous state
    is_terminal()                   -> True / False
    winner()                        -> 1, 2, 0 (draw) or None (game not over)
    copy()                          -> independent copy of the state

## evaluation.py (Moaz)
evaluate(state, player)             -> number (higher = better for `player`)

## players.py (Moaz)
random_move(state)                  -> move
greedy_move(state)                  -> move

## search.py (Yousef)
best_move(state, depth, use_alphabeta=True, time_limit=None) -> (move, stats)
stats = {"nodes": int, "pruned": int, "time": float}

## match.py (Yousef)
play_match(player_a, player_b, n_games, size) -> {"a_wins": int, "b_wins": int, "draws": int}

## gui.py, main.py (Ali)
Uses only the functions above. Entry point: python src/main.py