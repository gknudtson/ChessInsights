import random
import time
from dataclasses import dataclass
from math import inf

from chess_insights.engine.evaluation import evaluate, CHECKMATE_SCORE
from chess_insights.game.board_state import BoardState
from chess_insights.game.chess_board import ChessBoard
from chess_insights.game.move import Move
from chess_insights.util.enum_chess_piece_type import Color


@dataclass(frozen=True)
class SearchResult:
    """The outcome of a search. A positive score means White is ahead.

    move is None when the game is over and there are no legal moves.
    """
    move: Move | None
    score: int
    depth: int
    positions_evaluated: int
    time_searched: float


class Engine(ChessBoard):
    def __init__(self, board_state: BoardState | None = None):
        super().__init__(board_state=board_state)

    def generate_move(self) -> SearchResult:
        """Search the engine's current board and return the result, including the best move.

        Raises ValueError if the game is over and there are no legal moves.
        """
        result = self.search(depth=2)
        if result.move is None:
            raise ValueError("Cannot generate a move: there are no legal moves.")
        return result

    def __set_board_state(self, board_state: BoardState):
        self._board_state = board_state

    def search(self,
               board_state: BoardState | None = None,
               depth: int = 2
               ) -> SearchResult:
        """Find the best move for the side to move, looking depth plies ahead.

        A ply is one move by one side, so depth 2 is one move by each side.
        Searches the engine's own board if board_state is not given. The engine's board
        is the same after the search as it was before.
        """
        if depth < 1:
            raise ValueError(f"Search depth must be at least 1, got {depth}.")
        original_board_state = self._board_state
        if board_state is None:
            board_state = original_board_state

        start_time = time.perf_counter()
        try:
            score, move, positions_evaluated = self._nega_max(board_state, depth)
        finally:
            # nega_max moves the engine to other positions, so always put its board back
            self.__set_board_state(original_board_state)
        time_searched = time.perf_counter() - start_time

        # nega_max scores for the side to move, but the result is positive for White
        white_score = score if board_state.is_whites_turn else -score
        return SearchResult(move, white_score, depth, positions_evaluated, time_searched)

    def _nega_max(self,
                  position: BoardState,
                  plies: int
                  ) -> tuple[int, Move | None, int]:
        """Return the best score, the best move and the number of positions evaluated.

        The score is from the point of view of the side to move in position.
        """
        if plies == 0:
            # evaluate is positive for White, so flip it when Black is to move
            sign = 1 if position.is_whites_turn else -1
            return sign * evaluate(position), None, 1

        self.__set_board_state(position)
        valid_moves = self.get_valid_moves()
        if not valid_moves:
            # The game is over.
            color = Color.WHITE if position.is_whites_turn else Color.BLACK
            if self.is_king_in_check(position, color):
                # Checkmate: always bad for the side to move, whichever color it is.
                # More plies left means a faster mate, which gives a bigger score.
                return -(CHECKMATE_SCORE + plies), None, 0
            # Stalemate
            return 0, None, 0

        best_score = -inf
        best_moves = []
        positions_evaluated = 0
        for move in valid_moves:
            # The previous move's search left the engine on another position, so reset it
            self.__set_board_state(position)
            new_board_state = self._apply_move(move.origin, move.target, move.promotion)
            opponent_score, _, evaluated = self._nega_max(new_board_state, plies - 1)
            # What is good for the opponent is equally bad for us
            score = -opponent_score
            positions_evaluated += evaluated
            if score > best_score:
                best_score = score
                best_moves = [move]
            elif score == best_score:
                best_moves.append(move)
        # Every move in best_moves has the same score, so pick one at random
        return int(best_score), random.choice(best_moves), positions_evaluated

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
