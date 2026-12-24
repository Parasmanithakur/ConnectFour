ROWS = 6
COLS = 7
EMPTY = '--'
# right, down, down-right, up-right
DIRECTIONS = ((0, 1), (1, 0), (1, 1), (-1, 1))


class GameState():

    def __init__(self):
        self.board = [[EMPTY] * COLS for _ in range(ROWS)]
        self.connectmate = False
        self.stalemate = False
        self.moveLog = []

    def makeMove(self, move, player):
        """Play (row, col). Player 1 is 'G' (yellow pieces), player 0 is 'R'."""
        row, col = move
        self.board[row][col] = 'G' if player else 'R'
        self.moveLog.append((row, col))
        self.connectmate = self.isConnected(row, col)
        self.stalemate = (not self.connectmate
                          and len(self.moveLog) == ROWS * COLS)

    def getValidMoves(self):
        """The landing square of every column that still has room."""
        validMoves = []
        for c in range(COLS):
            for r in range(ROWS - 1, -1, -1):
                if self.board[r][c] == EMPTY:
                    validMoves.append((r, c))
                    break
        return validMoves

    def isConnected(self, row, col):
        """True if the piece at (row, col) is part of four in a row.

        Only the last piece played can complete a line, so checking the lines
        through it is enough.
        """
        color = self.board[row][col]
        if color == EMPTY:
            return False
        for dr, dc in DIRECTIONS:
            count = 1
            for sign in (1, -1):
                r, c = row + sign * dr, col + sign * dc
                while (0 <= r < ROWS and 0 <= c < COLS
                       and self.board[r][c] == color):
                    count += 1
                    r += sign * dr
                    c += sign * dc
            if count >= 4:
                return True
        return False

    def undoMove(self):
        if len(self.moveLog) == 0:
            return
        row, col = self.moveLog.pop()
        self.board[row][col] = EMPTY
        self.connectmate = self.stalemate = False
