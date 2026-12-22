import unittest

from parameterized import parameterized

from chess_insights.game.chess_board import ChessBoard
from chess_insights.game.move import Move
from chess_insights.util.enum_chess_piece_type import ChessPieceType
from chess_insights.util.enum_square import Square


class TestMove(unittest.TestCase):
    def test_move_has_no_promotion_by_default(self):
        move = Move(Square.e2.value, Square.e4.value)
        self.assertEqual(move.origin, Square.e2.value)
        self.assertEqual(move.target, Square.e4.value)
        self.assertIsNone(move.promotion)

    def test_moves_with_different_promotions_are_not_equal(self):
        knight = Move(Square.e7.value, Square.e8.value, ChessPieceType.KNIGHT)
        queen = Move(Square.e7.value, Square.e8.value, ChessPieceType.QUEEN)
        self.assertNotEqual(knight, queen)

    def test_get_valid_moves_returns_moves(self):
        valid_moves = ChessBoard().get_valid_moves()
        self.assertEqual(len(valid_moves), 20)
        self.assertIn(Move(Square.e2.value, Square.e4.value), valid_moves)

    @parameterized.expand([
        ("white", "8/4P3/8/8/8/8/8/k6K w - - 0 1", Square.e7, [Square.e8]),
        ("black", "k6K/8/8/8/8/8/4p3/8 b - - 0 1", Square.e2, [Square.e1]),
        ("white_with_capture", "3r4/4P3/8/8/8/8/8/k6K w - - 0 1", Square.e7,
         [Square.d8, Square.e8]),
    ])
    def test_get_valid_moves_expands_promotions(self, _, fen, origin, targets):
        """Each promotion square should give one move per promotion piece."""
        pawn_moves = [move for move in ChessBoard(fen).get_valid_moves()
                      if move.origin == origin.value]
        expected = [
            Move(origin.value, target.value, piece)
            for target in targets
            for piece in (ChessPieceType.KNIGHT, ChessPieceType.BISHOP,
                          ChessPieceType.ROOK, ChessPieceType.QUEEN)
        ]
        # Same moves in any order, with no extras or duplicates
        self.assertCountEqual(pawn_moves, expected)


if __name__ == "__main__":
    unittest.main()
