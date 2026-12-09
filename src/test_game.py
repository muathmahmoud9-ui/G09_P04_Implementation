"""Unit tests for the Pente rules."""
from game import GameState, WHITE, BLACK, EMPTY


def test_capture_and_undo():
    g = GameState(19)
    g.board[9][9] = WHITE
    g.board[9][10] = BLACK
    g.board[9][11] = BLACK
    g.stones = 3
    g.player = WHITE
    rec = g.apply((9, 12))
    assert g.board[9][10] == EMPTY and g.board[9][11] == EMPTY
    assert g.captures[WHITE] == 2
    g.undo(rec)
    assert g.board[9][10] == BLACK and g.board[9][11] == BLACK
    assert g.captures[WHITE] == 0 and g.stones == 3 and g.player == WHITE


def test_five_in_a_row():
    g = GameState(19)
    for c in range(5, 9):
        g.board[9][c] = WHITE
    g.stones = 4
    g.player = WHITE
    g.apply((9, 9))
    assert g.winner() == WHITE and g.is_terminal()


def test_occupied_square_rejected():
    g = GameState(19)
    g.apply((9, 9))
    try:
        g.apply((9, 9))
        assert False, "should have raised"
    except ValueError:
        pass


def test_ten_captured_stones_win():
    g = GameState(19)
    g.captures[WHITE] = 10
    assert g.winner() == WHITE


if __name__ == "__main__":
    test_capture_and_undo()
    test_five_in_a_row()
    test_occupied_square_rejected()
    test_ten_captured_stones_win()
    print("All tests passed")