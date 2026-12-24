import pygame as p
import ConnectFourEngine
import smartMoveFinder
from ConnectFourEngine import ROWS, COLS, EMPTY

SQ_SIZE = 85
RADIUS = 34
BOARD_WIDTH = COLS * SQ_SIZE
BOARD_HEIGHT = ROWS * SQ_SIZE
MAX_FPS = 15
DROP_FPS = 20  # rows a falling piece passes per second

BLUE = p.Color(59, 74, 204)
WHITE = p.Color(255, 255, 255)
YELLOW = p.Color(255, 255, 0)
RED = p.Color(255, 0, 0)

HUMAN = 1  # yellow, moves first
AI = 0  # red


def main():
    p.init()
    p.display.set_caption("Connect Four")
    screen = p.display.set_mode((BOARD_WIDTH, BOARD_HEIGHT))
    clock = p.time.Clock()
    gs = ConnectFourEngine.GameState()
    player = HUMAN
    running = True
    while running:
        for e in p.event.get():
            if e.type == p.QUIT:
                running = False
            elif e.type == p.MOUSEBUTTONDOWN and e.button == 1:
                if player == HUMAN and not isGameOver(gs):
                    col = e.pos[0] // SQ_SIZE
                    for move in gs.getValidMoves():
                        if move[1] == col:
                            playMove(move, screen, clock, gs, player)
                            player = AI
            elif e.type == p.KEYDOWN and e.key == p.K_z:
                player = undoTurn(gs, player)

        drawGameState(screen, gs, player)
        p.display.flip()

        if running and player == AI and not isGameOver(gs):
            move = smartMoveFinder.findBestMove(gs, gs.getValidMoves(), player)
            playMove(move, screen, clock, gs, player)
            player = HUMAN

        clock.tick(MAX_FPS)
    p.quit()


def isGameOver(gs):
    return gs.connectmate or gs.stalemate


def playMove(move, screen, clock, gs, player):
    animateMove(move, screen, clock, gs, player)
    gs.makeMove(move, player)


def undoTurn(gs, player):
    """Take back moves until it is the human's turn again; returns who moves."""
    while gs.moveLog:
        gs.undoMove()
        player = 1 - player
        if player == HUMAN:
            break
    return player


def drawGameState(screen, gs, player):
    drawBoard(screen, gs)
    if gs.connectmate:
        # player is the side to move, so the other side made the winning move
        drawEndGameText(screen, "Red WINS" if player == HUMAN else "Yellow WINS")
    elif gs.stalemate:
        drawEndGameText(screen, "Draw")


def drawBoard(screen, gs):
    screen.fill(BLUE)
    for r in range(ROWS):
        for c in range(COLS):
            piece = gs.board[r][c]
            color = WHITE if piece == EMPTY else YELLOW if piece == 'G' else RED
            drawPiece(screen, r, c, color)


def drawPiece(screen, row, col, color):
    center = (col * SQ_SIZE + SQ_SIZE // 2, row * SQ_SIZE + SQ_SIZE // 2)
    p.draw.circle(screen, color, center, RADIUS)


def drawEndGameText(screen, text):
    font = p.font.SysFont("Helvetica", 48, True, False)
    shadow = font.render(text, True, p.Color("White"))
    label = font.render(text, True, p.Color("Black"))
    rect = label.get_rect(center=(BOARD_WIDTH // 2, BOARD_HEIGHT // 2))
    screen.blit(shadow, rect.move(2, 2))
    screen.blit(label, rect)


def animateMove(move, screen, clock, gs, player):
    for row in range(move[0]):
        drawBoard(screen, gs)
        drawPiece(screen, row, move[1], YELLOW if player else RED)
        p.display.flip()
        clock.tick(DROP_FPS)


if __name__ == "__main__":
    main()
