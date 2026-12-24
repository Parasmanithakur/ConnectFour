"""Minimax with alpha-beta pruning.

Scores are always from the same point of view: positive is good for player 1
('G'), who maximises, and negative is good for player 0 ('R'), who minimises.
"""
from ConnectFourEngine import ROWS, COLS, DIRECTIONS

CONNECTMATE = 100000  # far larger than any score scoreBoard can give
STALEMATE = 0
DEPTH = 7

# Value of a line of four squares holding only one colour, by piece count.
LINE_SCORES = (0, 1, 4, 16)
CENTER_BONUS = 3

# Every line of four squares on the board.
LINES = [
    tuple((r + i * dr, c + i * dc) for i in range(4))
    for r in range(ROWS) for c in range(COLS) for dr, dc in DIRECTIONS
    if 0 <= r + 3 * dr < ROWS and 0 <= c + 3 * dc < COLS
]


def scoreBoard(gs):
    """Estimate an unfinished position from the lines each side can still make."""
    board = gs.board
    score = 0
    for (r0, c0), (r1, c1), (r2, c2), (r3, c3) in LINES:
        line = (board[r0][c0], board[r1][c1], board[r2][c2], board[r3][c3])
        green = line.count('G')
        red = line.count('R')
        if red == 0:
            score += LINE_SCORES[green]
        elif green == 0:
            score -= LINE_SCORES[red]
    for r in range(ROWS):
        piece = board[r][COLS // 2]
        if piece == 'G':
            score += CENTER_BONUS
        elif piece == 'R':
            score -= CENTER_BONUS
    return score


def orderMoves(validMoves):
    """Central columns first: they are usually best, so more gets pruned."""
    return sorted(validMoves, key=lambda move: abs(move[1] - COLS // 2))


def findBestMove(gs, validMoves, player, depth=DEPTH):
    """Best move for player, or None if there are no valid moves."""
    bestMove = None
    alpha, beta = -float('inf'), float('inf')
    for move in orderMoves(validMoves):
        gs.makeMove(move, player)
        score = findMove(gs, depth - 1, alpha, beta, 1 - player)
        gs.undoMove()
        if player and score > alpha:
            alpha, bestMove = score, move
        elif not player and score < beta:
            beta, bestMove = score, move
    return bestMove


def findMove(gs, depth, alpha, beta, player):
    """Score of the position with player to move."""
    if gs.connectmate:
        # The side that just moved won. Adding depth prefers quicker wins
        # and slower losses.
        return -(CONNECTMATE + depth) if player else CONNECTMATE + depth
    if gs.stalemate:
        return STALEMATE
    if depth == 0:
        return scoreBoard(gs)

    best = -float('inf') if player else float('inf')
    for move in orderMoves(gs.getValidMoves()):
        gs.makeMove(move, player)
        score = findMove(gs, depth - 1, alpha, beta, 1 - player)
        gs.undoMove()
        if player:
            best = max(best, score)
            alpha = max(alpha, best)
        else:
            best = min(best, score)
            beta = min(beta, best)
        if alpha >= beta:
            break
    return best
