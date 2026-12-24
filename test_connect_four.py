"""Run with: python -m unittest"""
import random
import unittest

import smartMoveFinder as ai
from ConnectFourEngine import GameState, ROWS, COLS


def play(cols, player=1):
    """Drop pieces in the given columns, alternating from player."""
    gs = GameState()
    for col in cols:
        gs.makeMove(next(m for m in gs.getValidMoves() if m[1] == col), player)
        player = 1 - player
    return gs, player


def hasFour(gs, color):
    return any(all(gs.board[r][c] == color for r, c in line)
               for line in ai.LINES)


def winningMoves(gs, player):
    wins = []
    for move in gs.getValidMoves():
        gs.makeMove(move, player)
        if gs.connectmate:
            wins.append(move)
        gs.undoMove()
    return wins


def randomPosition(rng, moves):
    """An unfinished random position after the given number of moves."""
    while True:
        gs, player = GameState(), 1
        for _ in range(moves):
            gs.makeMove(rng.choice(gs.getValidMoves()), player)
            player = 1 - player
            if gs.connectmate:
                break
        else:
            return gs, player


def minimax(gs, depth, player):
    """Plain minimax, to check that pruning never changes the result."""
    if gs.connectmate or gs.stalemate or depth == 0:
        return ai.findMove(gs, depth, -float('inf'), float('inf'), player)
    scores = []
    for move in gs.getValidMoves():
        gs.makeMove(move, player)
        scores.append(minimax(gs, depth - 1, 1 - player))
        gs.undoMove()
    return max(scores) if player else min(scores)


class EngineTest(unittest.TestCase):

    def test_board_is_standard_size(self):
        self.assertEqual((ROWS, COLS), (6, 7))
        self.assertEqual(len(GameState().getValidMoves()), 7)
        self.assertEqual(len(ai.LINES), 69)

    def test_win_detected_exactly_when_four_connected(self):
        rng = random.Random(1)
        endings = {'win': 0, 'draw': 0}
        for _ in range(1500):
            gs, player = GameState(), 1
            while not (gs.connectmate or gs.stalemate):
                gs.makeMove(rng.choice(gs.getValidMoves()), player)
                player = 1 - player
                self.assertEqual(gs.connectmate,
                                 hasFour(gs, 'G') or hasFour(gs, 'R'))
            endings['win' if gs.connectmate else 'draw'] += 1
        self.assertGreater(endings['win'], 0)
        self.assertGreater(endings['draw'], 0)

    def test_undo_restores_position(self):
        gs, _ = play([3, 0, 3, 0, 3, 0, 3])
        self.assertTrue(gs.connectmate)
        for _ in range(7):
            gs.undoMove()
        self.assertEqual(gs.board, GameState().board)
        self.assertFalse(gs.connectmate)


class AITest(unittest.TestCase):

    def test_takes_an_immediate_win(self):
        rng = random.Random(2)
        checked = {0: 0, 1: 0}
        while min(checked.values()) < 10:
            gs, player = randomPosition(rng, rng.randint(8, 20))
            wins = winningMoves(gs, player)
            if wins:
                self.assertIn(
                    ai.findBestMove(gs, gs.getValidMoves(), player, 4), wins)
                checked[player] += 1

    def test_blocks_a_single_threat(self):
        rng = random.Random(3)
        checked = {0: 0, 1: 0}
        while min(checked.values()) < 10:
            gs, player = randomPosition(rng, rng.randint(8, 20))
            threats = winningMoves(gs, 1 - player)
            if len(threats) == 1 and not winningMoves(gs, player):
                self.assertEqual(
                    ai.findBestMove(gs, gs.getValidMoves(), player, 4),
                    threats[0])
                checked[player] += 1

    def test_pruning_matches_plain_minimax(self):
        rng = random.Random(4)
        for _ in range(12):
            gs, player = randomPosition(rng, rng.randint(0, 24))
            self.assertEqual(
                ai.findMove(gs, 4, -float('inf'), float('inf'), player),
                minimax(gs, 4, player))

    def test_always_returns_a_legal_move_even_when_losing(self):
        # Yellow has three in a row on the bottom with both ends open.
        gs, player = play([2, 2, 3, 3, 4])
        move = ai.findBestMove(gs, gs.getValidMoves(), player)
        self.assertIn(move, gs.getValidMoves())

    def test_beats_a_random_player(self):
        rng = random.Random(5)
        for aiPlayer in (0, 1, 0, 1):
            gs, player = GameState(), 1
            while not (gs.connectmate or gs.stalemate):
                moves = gs.getValidMoves()
                move = (ai.findBestMove(gs, moves, player, 3)
                        if player == aiPlayer else rng.choice(moves))
                gs.makeMove(move, player)
                player = 1 - player
            self.assertTrue(gs.connectmate)
            self.assertEqual(1 - player, aiPlayer)


if __name__ == '__main__':
    unittest.main()
