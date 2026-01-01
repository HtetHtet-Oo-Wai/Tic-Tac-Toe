% Define board dimensions
board_width(7).
board_height(6).

:- discontiguous evaluate_board/3.
:- discontiguous cutoff/4.

% Check if the board is full (i.e., no valid moves)
full_board(Board) :-
    board_width(W),
    \+ (between(1, W, Col), valid_move(Board, Col)).

% Find all valid columns for the next move
valid_moves(Board, ValidMoves) :-
    board_width(W),
    findall(Col, (between(1, W, Col), valid_move(Board, Col)), ValidMoves).

% Check if a move in a given column is valid
valid_move(Board, Col) :-
    board_height(H),
    nth1(H, Board, LastRow),
    nth1(Col, LastRow, 0).

% Perform a move by placing the Player's piece in the first available row in the given column
move(Board, Column, Player, NewBoard) :-
    find_empty_row(Board, Column, Row),
    place_piece(Board, Row, Column, Player, NewBoard).

% Helper predicate to find the first empty row in the column
find_empty_row(Board, Column, Row) :-
    between(1, 6, Row),
    nth1(Row, Board, BoardRow),
    nth1(Column, BoardRow, 0),
    \+ (Row1 is Row + 1, Row1 =< 6, nth1(Row1, Board, NextRow), nth1(Column, NextRow, 0)).

% Place a piece in the specified row and column for the player
place_piece(Board, Row, Column, Player, NewBoard) :-
    nth1(Row, Board, OldRow),
    replace_in_list(OldRow, Column, Player, NewRow),
    replace_in_list(Board, Row, NewRow, NewBoard).

% Replace an element in a list at a specified index
replace_in_list([_|T], 1, Elem, [Elem|T]).
replace_in_list([H|T], Index, Elem, [H|R]) :-
    Index > 1,
    Index1 is Index - 1,
    replace_in_list(T, Index1, Elem, R).

% Evaluate the board
evaluate_board(Board, Player, Value) :-
    (winning_move(Board, Player) -> Value = 10000;
     winning_move(Board, 3 - Player) -> Value = -10000;
     score_board(Board, Player, Value)).

% Winning condition
winning_move(Board, Piece) :-
    horizontal_win(Board, Piece);
    vertical_win(Board, Piece);
    diagonal_win(Board, Piece).

% Horizontal win
horizontal_win(Board, Piece) :-
    board_height(H),
    board_width(W),
    between(1, H, Row),
    between(1, W, Col),
    Col2 is Col + 1,
    Col3 is Col + 2,
    Col4 is Col + 3,
    nth1(Row, Board, BoardRow),
    nth1(Col, BoardRow, Piece),
    nth1(Col2, BoardRow, Piece),
    nth1(Col3, BoardRow, Piece),
    nth1(Col4, BoardRow, Piece).

% Vertical win
vertical_win(Board, Piece) :-
    board_width(W),
    board_height(H),
    between(1, W, Col),
    between(1, H, Row),
    Row2 is Row + 1,
    Row3 is Row + 2,
    Row4 is Row + 3,
    nth1(Row, Board, BoardRow),
    nth1(Col, BoardRow, Piece),
    nth1(Row2, Board, BoardRow2),
    nth1(Col, BoardRow2, Piece),
    nth1(Row3, Board, BoardRow3),
    nth1(Col, BoardRow3, Piece),
    nth1(Row4, Board, BoardRow4),
    nth1(Col, BoardRow4, Piece).

% Diagonal win (positive slope)
diagonal_win(Board, Piece) :-
    board_width(W),
    board_height(H),
    between(1, W, Col),
    between(1, H, Row),
    Col2 is Col + 1,
    Row2 is Row + 1,
    Col3 is Col + 2,
    Row3 is Row + 2,
    Col4 is Col + 3,
    Row4 is Row + 3,
    nth1(Row, Board, BoardRow),
    nth1(Col, BoardRow, Piece),
    nth1(Row2, Board, BoardRow2),
    nth1(Col2, BoardRow2, Piece),
    nth1(Row3, Board, BoardRow3),
    nth1(Col3, BoardRow3, Piece),
    nth1(Row4, Board, BoardRow4),
    nth1(Col4, BoardRow4, Piece).

% Diagonal win (negative slope)
diagonal_win(Board, Piece) :-
    board_width(W),
    board_height(H),
    between(1, W, Col),
    between(4, H, Row),
    Col2 is Col + 1,
    Row2 is Row - 1,
    Col3 is Col + 2,
    Row3 is Row - 2,
    Col4 is Col + 3,
    Row4 is Row - 3,
    nth1(Row, Board, BoardRow),
    nth1(Col, BoardRow, Piece),
    nth1(Row2, Board, BoardRow2),
    nth1(Col2, BoardRow2, Piece),
    nth1(Row3, Board, BoardRow3),
    nth1(Col3, BoardRow3, Piece),
    nth1(Row4, Board, BoardRow4),
    nth1(Col4, BoardRow4, Piece).

% Check for a threatening move from Player 1 (three consecutive pieces with an open space)
threatening_move(Board, Piece, Move) :-
    valid_moves(Board, ValidMoves),
    member(Move, ValidMoves),
    move(Board, Move, Piece, NewBoard),
    winning_move(NewBoard, Piece).

% Minimax algorithm with alpha-beta pruning
minimax(Board, Depth,alpha,beta, MaximizingPlayer, BestColumn, BestValue) :-
    (Depth = 0 ; full_board(Board)) ->
        evaluate_board(Board, 1, BestValue),
        BestColumn = -1;
    (MaximizingPlayer = true ->
        find_best_move(Board, Depth,alpha,beta, 1, BestColumn, BestValue);
        find_best_move(Board, Depth,alpha,beta, 2, BestColumn, BestValue)).

% Evaluate and find the best move using minimax
find_best_move(Board, Depth,alpha,beta, Player, BestColumn, BestValue) :-
    valid_moves(Board, ValidMoves),
    BestValueIn is (Player = 1 -> -10000 ; 10000),
    best_move(Board, Depth,alpha,beta, Player, ValidMoves, BestColumn, BestValueIn, BestValue).

% Iterate over all valid moves to find the best one
best_move(_, _, _, _, _, [], BestColumn, BestValue, BestValue) :-
    BestColumn = -1.

best_move(Board, Depth,alpha,beta, Player, [Move|Moves], BestColumn, BestValueIn, BestValueOut) :-
    move(Board, Move, Player, NewBoard),
    NewDepth is Depth - 1,
    Opponent is 3 - Player,
    minimax(NewBoard, NewDepth,alpha,beta, Opponent, _, Value),
    (Player = 1, Value > BestValueIn ->
        NewAlpha is max(alpha, Value),
        NewBestValue = Value,
        NewBestColumn = Move;
     Player = 2, Value < BestValueIn ->
        NewBeta is min(beta, Value),
        NewBestValue = Value,
        NewBestColumn = Move;
     NewBestValue = BestValueIn, NewBestColumn = BestColumn),
    cutoff(Player, NewAlpha, NewBeta, Cutoff),
    (Cutoff = true ->
        BestValueOut = NewBestValue,
        BestColumn = NewBestColumn;
     best_move(Board, Depth, NewAlpha, NewBeta, Player, Moves, BestColumn, NewBestValue, BestValueOut)).

% Cutoff condition to stop searching further down the tree
cutoff(true,alpha,beta, Cutoff) :- alpha >=beta, Cutoff = true.
cutoff(false,alpha,beta, Cutoff) :- beta =<alpha, Cutoff = true.
cutoff(_, _, _, false).

% Evaluate the board for scoring
score_board(Board, Player, Score) :-
    score_horizontal(Board, Player, HorizontalScore),
    score_vertical(Board, Player, VerticalScore),
    score_diagonal(Board, Player, DiagonalScore),
    Score is HorizontalScore + VerticalScore + DiagonalScore.

% Scoring for horizontal lines
score_horizontal(Board, Player, Score) :-
    aggregate_all(sum(ScoreLine), score_lines_horizontal(Board, Player, ScoreLine), Score).

score_lines_horizontal(Board, Player, ScoreLine) :-
    board_height(H),
    board_width(W),
    between(1, H, Row),
    between(1, W, Col),
    score_position(Board, Row, Col, 1, 0, Player, ScoreLine).

% Scoring for vertical lines
score_vertical(Board, Player, Score) :-
    aggregate_all(sum(ScoreLine), score_lines_vertical(Board, Player, ScoreLine), Score).

score_lines_vertical(Board, Player, ScoreLine) :-
    board_height(H),
    board_width(W),
    between(1, H, Row),
    between(1, W, Col),
    score_position(Board, Row, Col, 0, 1, Player, ScoreLine).

% Scoring for diagonal lines
score_diagonal(Board, Player, Score) :-
    aggregate_all(sum(ScoreLine), score_lines_diagonal(Board, Player, ScoreLine), Score).

score_lines_diagonal(Board, Player, ScoreLine) :-
    board_height(H),
    board_width(W),
    between(1, H, Row),
    between(1, W, Col),
    (score_position(Board, Row, Col, 1, 1, Player, ScoreLine); % Positive slope
     score_position(Board, Row, Col, 1, -1, Player, ScoreLine)). % Negative slope

% Scoring a position on the board based on potential line completions
score_position(Board, Row, Col, RowDelta, ColDelta, Player, Score) :-
    check_line(Board, Row, Col, RowDelta, ColDelta, Player, Count),
    (Count >= 3 -> Score is 1000; % Increased weight for 3 in a row
     Count = 2 -> Score is 100;
     Count = 1 -> Score is 10;
     Score is 0).

% Helper to count consecutive pieces for a potential line
check_line(Board, Row, Col, RowDelta, ColDelta, Player, Count) :-
    board_height(H),
    board_width(W),
    Row >= 1, Row =< H,
    Col >= 1, Col =< W,
    nth1(Row, Board, BoardRow),
    nth1(Col, BoardRow, Player),
    NextRow is Row + RowDelta,
    NextCol is Col + ColDelta,
    check_line(Board, NextRow, NextCol, RowDelta, ColDelta, Player, NextCount),
    Count is NextCount + 1.

check_line(_, Row, Col, _, _, _, 0) :-
    Row < 1; Row > 6; Col < 1; Col > 7.
