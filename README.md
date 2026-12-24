# ConnectFour
An AI enabled ConnectFour game, played on the standard board of 7 columns by 6 rows.
Connect 4 pieces in a row horizontally, vertically or diagonally to win.

For GUI - pygame is used  
For AI - the minimax algorithm with alpha-beta pruning is used

![A game on the 7x6 board: yellow gets three in a row, and the AI (red) blocks it and wins on a diagonal](connect4.gif)

## Play in the browser

**[Play now](https://parasmanithakur.github.io/ConnectFour/)**

The web version is in `docs/`. To run it on your own computer, open `docs/index.html` in a browser; it needs no install or build step.

Click a column or press `1` to `7` to drop a piece, and press `Z` to undo.

## Play in Python

```
pip install pygame
python ConnectFourMain.py
```

You play yellow and move first. Click a column to drop a piece, and press `Z` to take back your last turn.

To make the AI stronger or faster, change `DEPTH` in `smartMoveFinder.py`.

## Test

```
python -m unittest
node --test tests/engine.test.js
```
