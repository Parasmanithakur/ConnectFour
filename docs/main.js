'use strict';

const HUMAN = 1; // yellow
const AI = 0; // red
const AI_DELAY = 550; // ms, long enough for the human's piece to land

const boardEl = document.getElementById('board');
const statusEl = document.getElementById('status');
const levelEl = document.getElementById('level');
const firstEl = document.getElementById('first');
const undoEl = document.getElementById('undo');

let gs;
let player; // side to move
let firstPlayer;
let aiTimer = null;

const columns = Array.from({ length: COLS }, (_, col) => {
  const button = document.createElement('button');
  button.type = 'button';
  button.className = 'column';
  button.innerHTML = '<span class="holes"><span class="pieces"></span><span class="front"></span></span>';
  button.addEventListener('click', () => humanMove(col));
  boardEl.append(button);
  return button;
});

function newGame() {
  clearTimeout(aiTimer);
  gs = new GameState();
  firstPlayer = player = Number(firstEl.value);
  render(false);
  scheduleAI();
}

function humanMove(col) {
  if (player !== HUMAN || gs.isOver) return;
  const move = gs.getValidMoves().find((m) => m[1] === col);
  if (move) play(move);
}

function play(move) {
  gs.makeMove(move, player);
  player = 1 - player;
  render(true);
  scheduleAI();
}

function scheduleAI() {
  if (player !== AI || gs.isOver) return;
  aiTimer = setTimeout(() => {
    play(findBestMove(gs, AI, Number(levelEl.value)));
  }, AI_DELAY);
}

function humanHasMoved() {
  return gs.moveLog.length > (firstPlayer === HUMAN ? 0 : 1);
}

// Take back the human's last move, and the AI's reply if it has made one.
function undo() {
  if (!humanHasMoved()) return;
  clearTimeout(aiTimer);
  do {
    gs.undoMove();
    player = 1 - player;
  } while (player !== HUMAN);
  render(false);
}

function statusText() {
  if (gs.winningLine) return player === HUMAN ? 'The computer wins' : 'You win!';
  if (gs.stalemate) return "It's a draw";
  return player === HUMAN ? 'Your turn' : 'The computer is thinking…';
}

function render(animateLast) {
  const last = gs.moveLog.at(-1);
  const isWinning = (row, col) =>
    gs.winningLine?.some(([r, c]) => r === row && c === col);

  columns.forEach((button, col) => {
    const pieces = [];
    const names = [];
    for (let row = ROWS - 1; row >= 0 && gs.board[row][col] !== EMPTY; row--) {
      const color = gs.board[row][col] === HUMAN ? 'yellow' : 'red';
      const piece = document.createElement('span');
      piece.className = `piece ${color}`;
      piece.style.setProperty('--row', row);
      if (isWinning(row, col)) piece.classList.add('won');
      if (animateLast && last[0] === row && last[1] === col) {
        piece.classList.add('dropped');
      }
      pieces.push(piece);
      names.push(color);
    }
    button.querySelector('.pieces').replaceChildren(...pieces);
    button.setAttribute('aria-label',
      `Column ${col + 1}, ${names.length ? `from the bottom: ${names.join(', ')}` : 'empty'}`);
    button.setAttribute('aria-disabled',
      player !== HUMAN || gs.isOver || names.length === ROWS);
  });

  statusEl.textContent = statusText();
  undoEl.disabled = !humanHasMoved();
}

undoEl.addEventListener('click', undo);
document.getElementById('new').addEventListener('click', newGame);
// Changing who starts must not throw away a game in progress.
firstEl.addEventListener('change', () => {
  if (!humanHasMoved() || gs.isOver) newGame();
});
document.addEventListener('keydown', (e) => {
  if (e.ctrlKey || e.metaKey || e.altKey || e.target.tagName === 'SELECT') return;
  if (e.key >= '1' && e.key <= String(COLS)) humanMove(Number(e.key) - 1);
  else if (e.key.toLowerCase() === 'z') undo();
});

newGame();
