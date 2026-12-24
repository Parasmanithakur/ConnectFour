// Run with: node --test tests/engine.test.js
'use strict';
const test = require('node:test');
const assert = require('node:assert');
const { ROWS, COLS, LINES, GameState, findBestMove, findMove } = require('../docs/engine.js');

// Small seeded generator, so failures can be repeated.
function seeded(seed) {
  return (n) => {
    seed = (seed * 48271) % 2147483647;
    return seed % n;
  };
}

const pick = (random, list) => list[random(list.length)];

const hasFour = (gs) => LINES.some((line) => {
  const [first, ...rest] = line.map(([r, c]) => gs.board[r][c]);
  return first !== null && rest.every((piece) => piece === first);
});

function winningMoves(gs, player) {
  return gs.getValidMoves().filter((move) => {
    gs.makeMove(move, player);
    const won = gs.winningLine !== null;
    gs.undoMove();
    return won;
  });
}

// An unfinished random position after the given number of moves.
function randomPosition(random, moves) {
  for (;;) {
    const gs = new GameState();
    let player = 1;
    while (gs.moveLog.length < moves && !gs.isOver) {
      gs.makeMove(pick(random, gs.getValidMoves()), player);
      player = 1 - player;
    }
    if (!gs.isOver) return { gs, player };
  }
}

function minimax(gs, depth, player) {
  if (gs.isOver || depth === 0) return findMove(gs, depth, -Infinity, Infinity, player);
  const scores = gs.getValidMoves().map((move) => {
    gs.makeMove(move, player);
    const score = minimax(gs, depth - 1, 1 - player);
    gs.undoMove();
    return score;
  });
  return player === 1 ? Math.max(...scores) : Math.min(...scores);
}

test('board is the standard size', () => {
  assert.deepStrictEqual([ROWS, COLS, LINES.length], [6, 7, 69]);
});

test('a win is detected exactly when four are connected', () => {
  const random = seeded(1);
  let draws = 0;
  for (let i = 0; i < 1500; i++) {
    const gs = new GameState();
    let player = 1;
    while (!gs.isOver) {
      gs.makeMove(pick(random, gs.getValidMoves()), player);
      player = 1 - player;
      assert.strictEqual(gs.winningLine !== null, hasFour(gs));
    }
    if (gs.stalemate) draws++;
  }
  assert.ok(draws > 0);
});

test('takes an immediate win, otherwise blocks a single threat', () => {
  const random = seeded(2);
  const checked = { win: [0, 0], block: [0, 0] };
  while (Math.min(...checked.win, ...checked.block) < 10) {
    const { gs, player } = randomPosition(random, 8 + random(13));
    const wins = winningMoves(gs, player);
    const threats = winningMoves(gs, 1 - player);
    if (!wins.length && threats.length !== 1) continue;
    const expected = wins.length ? wins : threats;
    const [, col] = findBestMove(gs, player, 4);
    assert.ok(expected.some((move) => move[1] === col));
    checked[wins.length ? 'win' : 'block'][player]++;
  }
});

test('pruning matches plain minimax', () => {
  const random = seeded(4);
  for (let i = 0; i < 12; i++) {
    const { gs, player } = randomPosition(random, random(25));
    assert.strictEqual(findMove(gs, 4, -Infinity, Infinity, player), minimax(gs, 4, player));
  }
});
