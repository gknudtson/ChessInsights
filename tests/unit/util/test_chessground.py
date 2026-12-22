import unittest

from chess_insights.game.move import Move
from chess_insights.util.chessground import moves_to_dests
from chess_insights.util.enum_chess_piece_type import ChessPieceType
from chess_insights.util.enum_square import Square


class TestChessground(unittest.TestCase):
    def test_moves_to_dests_groups_targets_by_origin(self):
        moves = [
            Move(Square.e2.value, Square.e3.value),
            Move(Square.e2.value, Square.e4.value),
            Move(Square.b1.value, Square.c3.value),
        ]
        self.assertEqual(moves_to_dests(moves), {"e2": ["e3", "e4"], "b1": ["c3"]})

    def test_moves_to_dests_lists_promotion_square_once(self):
        """The four promotion moves share a target, which should only be listed once."""
        moves = [
            Move(Square.e7.value, target.value, piece)
            for target in (Square.d8, Square.e8)
            for piece in (ChessPieceType.KNIGHT, ChessPieceType.BISHOP,
                          ChessPieceType.ROOK, ChessPieceType.QUEEN)
        ]
        self.assertEqual(moves_to_dests(moves), {"e7": ["d8", "e8"]})


if __name__ == "__main__":
    unittest.main()
