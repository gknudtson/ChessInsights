import time
from dataclasses import dataclass
from math import inf

from chess_insights.engine.evaluation import evaluate
from chess_insights.game.board_state import BoardState
from chess_insights.game.chess_board import ChessBoard
from chess_insights.game.move import Move

import random


@dataclass(frozen=True)
class SearchResult:
    """The outcome of a search. A positive score means White is ahead."""
    move: Move | None
    score: int
    depth: int
    positions_evaluated: int
    time_searched: float


class Engine(ChessBoard):
    def __init__(self,
                 board_state=None
                 ):
        super().__init__(board_state=board_state)

    def generate_move(self) -> Move:
        valid_moves = self.get_valid_moves()
        return random.choice(valid_moves)


    def __set_board_state(self,
                          board_state: BoardState
                          ):
        self._board_state = board_state


    def perft(
            self,
            depth: int,
            board_state: BoardState = ChessBoard(
                "rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1").board_state
    ) -> int:
        self.__set_board_state(board_state)
        if depth == 0:
            return 1
        valid_moves = self.get_valid_moves()
        if depth == 1:
            return len(valid_moves)
        num_positions = 0
        for move in valid_moves:
            self.__set_board_state(board_state)
            new_board_state = self._apply_move(move.origin, move.target, move.promotion)
            num_positions += self.perft(depth - 1, new_board_state)
        return num_positions

