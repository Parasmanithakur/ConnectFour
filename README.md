# ConnectFour
An AI enabled ConnectFour game, played on the standard board of 7 columns by 6 rows.
Connect 4 pieces in a row horizontally, vertically or diagonally to win.

For GUI - pygame is used  
For AI - the minimax algorithm with alpha-beta pruning is used

![](https://github.com/Parasmanithakur/ConnectFour/blob/main/connect4.gif)

## Play

```
pip install pygame
python ConnectFourMain.py
```

You play yellow and move first. Click a column to drop a piece, and press `Z` to take back your last turn.

To make the AI stronger or faster, change `DEPTH` in `smartMoveFinder.py`.

## Test

```
python -m unittest
```
