// Port of ConnectFourEngine.py and smartMoveFinder.py. Keep them in step.
'use strict';

const ROWS = 6;
const COLS = 7;
const EMPTY = null;
const CENTER = Math.floor(COLS / 2);
// right, down, down-right, up-right
const DIRECTIONS = [[0, 1], [1, 0], [1, 1], [-1, 1]];

function onBoard(row, col) {
  return row >= 0 && row < ROWS && col >= 0 && col < COLS;
}

class GameState {
  constructor() {
    this.board = Array.from({ length: ROWS }, () => Array(COLS).fill(EMPTY));
    this.winningLine = null; // squares of the finished line, once there is one
    this.stalemate = false;
    this.moveLog = [];
  }

  get isOver() {
    return this.winningLine !== null || this.stalemate;
  }

  // Play [row, col] for player 1 (yellow) or 0 (red).
  makeMove([row, col], player) {
    this.board[row][col] = player;
    this.moveLog.push([row, col]);
    this.winningLine = this.findLine(row, col);
    this.stalemate = !this.winningLine && this.moveLog.length === ROWS * COLS;
  }

  undoMove() {
    const move = this.moveLog.pop();
    if (!move) return;
    this.board[move[0]][move[1]] = EMPTY;
    this.winningLine = null;
    this.stalemate = false;
  }

  // The landing square of every column that still has room.
  getValidMoves() {
    const moves = [];
    for (let col = 0; col < COLS; col++) {
      for (let row = ROWS - 1; row >= 0; row--) {
        if (this.board[row][col] === EMPTY) {
          moves.push([row, col]);
          break;
        }
      }
    }
    return moves;
  }

  // Four or more connected squares through (row, col), or null. Only the last
  // piece played can complete a line, so checking its lines is enough.
  findLine(row, col) {
    const piece = this.board[row][col];
    for (const [dr, dc] of DIRECTIONS) {
      const line = [[row, col]];
      for (const sign of [1, -1]) {
        let r = row + sign * dr;
        let c = col + sign * dc;
        while (onBoard(r, c) && this.board[r][c] === piece) {
          line.push([r, c]);
          r += sign * dr;
          c += sign * dc;
        }
      }
      if (line.length >= 4) return line;
    }
    return null;
  }
}

// Minimax with alpha-beta pruning. Scores are always from the same point of
// view: positive is good for player 1, negative is good for player 0.
const CONNECTMATE = 100000; // far larger than any score scoreBoard can give
const STALEMATE = 0;
const LINE_SCORES = [0, 1, 4, 16]; // for a line of one colour, by piece count
const CENTER_BONUS = 3;

// Every line of four squares on the board.
const LINES = [];
for (let r = 0; r < ROWS; r++) {
  for (let c = 0; c < COLS; c++) {
    for (const [dr, dc] of DIRECTIONS) {
      if (onBoard(r + 3 * dr, c + 3 * dc)) {
        LINES.push([0, 1, 2, 3].map((i) => [r + i * dr, c + i * dc]));
      }
    }
  }
}

// Estimate an unfinished position from the lines each side can still make.
function scoreBoard(gs) {
  let score = 0;
  // Indexed loops: this runs at every leaf, and destructuring is far slower.
  for (let i = 0; i < LINES.length; i++) {
    const line = LINES[i];
    let yellow = 0;
    let red = 0;
    for (let j = 0; j < 4; j++) {
      const piece = gs.board[line[j][0]][line[j][1]];
      if (piece === 1) yellow++;
      else if (piece === 0) red++;
    }
    if (red === 0) score += LINE_SCORES[yellow];
    else if (yellow === 0) score -= LINE_SCORES[red];
  }
  for (let r = 0; r < ROWS; r++) {
    const piece = gs.board[r][CENTER];
    if (piece === 1) score += CENTER_BONUS;
    else if (piece === 0) score -= CENTER_BONUS;
  }
  return score;
}

// Central columns first: they are usually best, so more gets pruned.
function orderMoves(moves) {
  return moves.sort((a, b) => Math.abs(a[1] - CENTER) - Math.abs(b[1] - CENTER));
}

// Best move for player, or null if the board is full.
function findBestMove(gs, player, depth) {
  let bestMove = null;
  let alpha = -Infinity;
  let beta = Infinity;
  for (const move of orderMoves(gs.getValidMoves())) {
    gs.makeMove(move, player);
    const score = findMove(gs, depth - 1, alpha, beta, 1 - player);
    gs.undoMove();
    if (player === 1 && score > alpha) {
      alpha = score;
      bestMove = move;
    } else if (player === 0 && score < beta) {
      beta = score;
      bestMove = move;
    }
  }
  return bestMove;
}

// Score of the position with player to move.
function findMove(gs, depth, alpha, beta, player) {
  if (gs.winningLine) {
    // The side that just moved won. Adding depth prefers quicker wins and
    // slower losses.
    return player === 1 ? -(CONNECTMATE + depth) : CONNECTMATE + depth;
  }
  if (gs.stalemate) return STALEMATE;
  if (depth === 0) return scoreBoard(gs);

  let best = player === 1 ? -Infinity : Infinity;
  for (const move of orderMoves(gs.getValidMoves())) {
    gs.makeMove(move, player);
    const score = findMove(gs, depth - 1, alpha, beta, 1 - player);
    gs.undoMove();
    if (player === 1) {
      best = Math.max(best, score);
      alpha = Math.max(alpha, best);
    } else {
      best = Math.min(best, score);
      beta = Math.min(beta, best);
    }
    if (alpha >= beta) break;
  }
  return best;
}

// Lets Node run the tests; browsers load this file as a plain script.
if (typeof module !== 'undefined') {
  module.exports = { ROWS, COLS, LINES, GameState, findBestMove, findMove };
}
