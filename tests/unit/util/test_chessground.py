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


if __name__ == "__main__":
    unittest.main()
