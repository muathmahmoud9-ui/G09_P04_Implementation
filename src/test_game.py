"""Unit tests for the Pente rules."""
from game import GameState, WHITE, BLACK, EMPTY


def test_capture_and_undo():
    """Check that capture and undo restore the game state."""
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
    """Check that five horizontal stones win the game."""
    g = GameState(19)
    for c in range(5, 9):
        g.board[9][c] = WHITE
    g.stones = 4
    g.player = WHITE
    g.apply((9, 9))
    assert g.winner() == WHITE and g.is_terminal()


def test_occupied_square_rejected():
    """Check that placing a stone on an occupied square is rejected."""
    g = GameState(19)
    g.apply((9, 9))
    try:
        g.apply((9, 9))
        assert False, "should have raised"
    except ValueError:
        pass


def test_ten_captured_stones_win():
    """Check that ten captured stones win the game."""
    g = GameState(19)
    g.captures[WHITE] = 10
    assert g.winner() == WHITE


def test_diagonal_win():
    """Five diagonal stones must win the game."""
    g = GameState(9)
    for i in range(4):
        g.board[i][i] = WHITE
    g.stones = 4
    g.apply((4, 4))
    assert g.winner() == WHITE and g.is_terminal()


def test_double_capture():
    """One move can capture two pairs, and undo restores both."""
    g = GameState(9)
    g.board[4][1] = WHITE
    g.board[4][7] = WHITE
    for c in (2, 3, 5, 6):
        g.board[4][c] = BLACK
    g.stones = 6
    rec = g.apply((4, 4))
    assert g.captures[WHITE] == 4
    assert g.stones == 3
    for c in (2, 3, 5, 6):
        assert g.board[4][c] == EMPTY
    g.undo(rec)
    assert g.captures[WHITE] == 0 and g.stones == 6
    assert g.board[4][4] == EMPTY and g.player == WHITE
    for c in (2, 3, 5, 6):
        assert g.board[4][c] == BLACK


def test_full_board_draw():
    """A full board without a winning line or captures is a draw."""
    g = GameState(9)
    for r in range(g.size):
        for c in range(g.size):
            if (r + 2 * c) % 4 < 2:
                g.board[r][c] = WHITE
            else:
                g.board[r][c] = BLACK
    g.stones = g.size * g.size
    for r in range(g.size):
        for c in range(g.size):
            assert not g._five_in_a_row(r, c)
    g.last_move = (8, 8)
    assert g.winner() == EMPTY and g.is_terminal()


if __name__ == "__main__":
    test_capture_and_undo()
    test_five_in_a_row()
    test_occupied_square_rejected()
    test_ten_captured_stones_win()
    test_diagonal_win()
    test_double_capture()
    test_full_board_draw()
    print("All 7 tests passed")
