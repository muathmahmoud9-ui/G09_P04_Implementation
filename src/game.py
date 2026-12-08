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
        self.board = [[EMPTY] * size for _ in range(size)]
        self.player = WHITE
        self.captures = {WHITE: 0, BLACK: 0}   # stones captured by each player
        self.stones = 0                         # stones currently on the board
        self.last_move = None

    def copy(self):
        """Return an independent copy of this state."""
        new = GameState(self.size)
        new.board = [row[:] for row in self.board]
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