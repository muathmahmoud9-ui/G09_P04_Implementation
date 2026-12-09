"""Pente game engine: board, legal moves, captures and terminal test."""

EMPTY, WHITE, BLACK = 0, 1, 2

# The four line directions used to check for five in a row.
LINE_DIRS = [(0, 1), (1, 0), (1, 1), (1, -1)]
# All eight directions around a stone, used for captures.
ALL_DIRS = [(0, 1), (1, 0), (1, 1), (1, -1),
            (0, -1), (-1, 0), (-1, -1), (-1, 1)]


class GameState:
    """A Pente position: board, player to move and capture counts."""

    def __init__(self, size=19):
        """Create an empty game. White (1) moves first."""
        if size < 5:
            raise ValueError("Board size must be at least 5")
        self.size = size
        self.board = []
        for r in range(size):
            self.board.append([EMPTY] * size)
        self.player = WHITE
        self.captures = {WHITE: 0, BLACK: 0}   # stones captured by each player
        self.stones = 0                         # stones currently on the board
        self.last_move = None

    def copy(self):
        """Return an independent copy of this state."""
        new = GameState(self.size)
        new.board = []
        for row in self.board:
            new.board.append(row[:])
        new.player = self.player
        new.captures = dict(self.captures)
        new.stones = self.stones
        new.last_move = self.last_move
        return new

    def in_bounds(self, r, c):
        """True if (r, c) is on the board."""
        return 0 <= r < self.size and 0 <= c < self.size

    def get_moves(self):
        """Candidate moves: empty squares within 2 steps of any stone.
        On an empty board the only candidate is the centre."""
        if self.stones == 0:
            mid = self.size // 2
            return [(mid, mid)]
        moves = set()
        for r in range(self.size):
            for c in range(self.size):
                if self.board[r][c] != EMPTY:
                    for dr in range(-2, 3):
                        for dc in range(-2, 3):
                            nr, nc = r + dr, c + dc
                            if self.in_bounds(nr, nc) and self.board[nr][nc] == EMPTY:
                                moves.add((nr, nc))
        return sorted(moves)

    def apply(self, move):
        """Place a stone for the current player, remove captured pairs and
        switch player. Returns a record that undo() can use."""
        r, c = move
        if not self.in_bounds(r, c):
            raise ValueError("Move is outside the board")
        if self.board[r][c] != EMPTY:
            raise ValueError("That square is already occupied")

        me = self.player
        if me == WHITE:
            opp = BLACK
        else:
            opp = WHITE
        self.board[r][c] = me
        self.stones += 1

        # Capture: me, opp, opp, me in a straight line, with the new stone first.
        captured = []
        for dr, dc in ALL_DIRS:
            r1, c1 = r + dr, c + dc
            r2, c2 = r + 2 * dr, c + 2 * dc
            r3, c3 = r + 3 * dr, c + 3 * dc
            if (self.in_bounds(r3, c3)
                    and self.board[r1][c1] == opp
                    and self.board[r2][c2] == opp
                    and self.board[r3][c3] == me):
                self.board[r1][c1] = EMPTY
                self.board[r2][c2] = EMPTY
                captured.extend([(r1, c1), (r2, c2)])

        self.captures[me] += len(captured)
        self.stones -= len(captured)
        record = (move, me, captured, self.last_move)
        self.last_move = move
        self.player = opp
        return record

    def undo(self, record):
        """Restore the exact state before the apply() that made this record."""
        move, me, captured, prev_last = record
        if me == WHITE:
            opp = BLACK
        else:
            opp = WHITE
        r, c = move
        self.board[r][c] = EMPTY
        self.stones -= 1
        for (cr, cc) in captured:
            self.board[cr][cc] = opp
        self.stones += len(captured)
        self.captures[me] -= len(captured)
        self.last_move = prev_last
        self.player = me

    def _five_in_a_row(self, r, c):
        """True if the stone at (r, c) is part of a line of 5 or more."""
        colour = self.board[r][c]
        for dr, dc in LINE_DIRS:
            count = 1
            for sign in (1, -1):
                nr, nc = r + sign * dr, c + sign * dc
                while self.in_bounds(nr, nc) and self.board[nr][nc] == colour:
                    count += 1
                    nr += sign * dr
                    nc += sign * dc
            if count >= 5:
                return True
        return False

    def winner(self):
        """Return 1 (White), 2 (Black), 0 (draw) or None (game not over)."""
        for p in (WHITE, BLACK):
            if self.captures[p] >= 10:          # 10 stones = 5 pairs
                return p
        if self.last_move is not None:
            r, c = self.last_move
            if self._five_in_a_row(r, c):
                return self.board[r][c]
        if self.stones == self.size * self.size:
            return 0
        return None

    def is_terminal(self):
        """True if the game is over."""
        return self.winner() is not None    