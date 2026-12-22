import unittest

from parameterized import parameterized

from chess_insights.game.chess_board import ChessBoard
from chess_insights.util.enum_chess_piece_type import Color, ChessPieceType, ColorChessPiece
from chess_insights.engine.bitboard import BitBoard
from chess_insights.game.pawn import pawn_promotion, pawn_movement, \
    is_pawn_starting_rank, is_promotion, handle_en_passant, handle_en_passant_capture


class TestPawn(unittest.TestCase):
    def setUp(self):
        self.chess_board = ChessBoard()
        self.new_piece_locations = {}

    def test_pawn_double_move_sets_en_passant(self):
        origin_square = 8  # e2 (index 8 in bitboard)
        target_square = 24  # e4 (index 24 in bitboard)
        piece_type = Color.WHITE.get_color_piece_by_type(ChessPieceType.PAWN)
        en_passant_square = handle_en_passant(origin_square, target_square, piece_type.color)
        self.assertEqual(en_passant_square, 1 << 16)  # e3 should be en passant target

    def test_pawn_promotion(self):
        target_square = 56
        color = Color.WHITE
        piece_locations = {
            color.get_color_piece_by_type(ChessPieceType.PAWN): BitBoard(1 << target_square),
            color.get_color_piece_by_type(ChessPieceType.QUEEN): BitBoard(0)
        }
        pawn_promotion(target_square, piece_locations, color)
        self.assertEqual(piece_locations[color.get_color_piece_by_type(ChessPieceType.PAWN)].board,
                         0)
        self.assertNotEqual(
            piece_locations[color.get_color_piece_by_type(ChessPieceType.QUEEN)].board, 0)

    @parameterized.expand([
        ("white_knight", ColorChessPiece.WHITE_KNIGHT, 60),  # e8
        ("white_bishop", ColorChessPiece.WHITE_BISHOP, 60),
        ("white_rook", ColorChessPiece.WHITE_ROOK, 60),
        ("white_queen", ColorChessPiece.WHITE_QUEEN, 60),
        ("black_knight", ColorChessPiece.BLACK_KNIGHT, 4),  # e1
        ("black_bishop", ColorChessPiece.BLACK_BISHOP, 4),
        ("black_rook", ColorChessPiece.BLACK_ROOK, 4),
        ("black_queen", ColorChessPiece.BLACK_QUEEN, 4),
    ])
    def test_pawn_promotion_to_piece(self, _, promoted_piece, target_square):
        color = promoted_piece.color
        piece_locations = {piece: BitBoard(0) for piece in ColorChessPiece}
        piece_locations[color.get_color_piece_by_type(ChessPieceType.PAWN)].set_bit(target_square)

        pawn_promotion(target_square, piece_locations, color, promoted_piece.piece_type)

        # Only the chosen piece's board is occupied, so this gets the correct board
        occupied = {piece: board.board for piece, board in piece_locations.items() if board.board}
        # Checks that the occupied bitboard is correct
        self.assertEqual(occupied, {promoted_piece: 1 << target_square})

    def test_pawn_movement_white(self):
        square = 8  # e2
        move1, move2 = pawn_movement(Color.WHITE, square)
        self.assertEqual(move1, 16)  # e3
        self.assertEqual(move2, 24)  # e4

    def test_pawn_movement_black(self):
        square = 48  # e7
        move1, move2 = pawn_movement(Color.BLACK, square)
        self.assertEqual(move1, 40)  # e6
        self.assertEqual(move2, 32)  # e5

    def test_pawn_starting_rank(self):
        self.assertTrue(is_pawn_starting_rank(8, Color.WHITE))  # White's second rank
        self.assertFalse(is_pawn_starting_rank(24, Color.WHITE))  # Not on the second rank
        self.assertTrue(is_pawn_starting_rank(48, Color.BLACK))  # Black's seventh rank
        self.assertFalse(is_pawn_starting_rank(40, Color.BLACK))  # Not on the seventh rank

    def test_is_promotion_white_pawn_on_last_rank(self):
        self.assertTrue(is_promotion(ColorChessPiece.WHITE_PAWN, 60))  # e8

    def test_is_promotion_white_pawn_before_last_rank(self):
        self.assertFalse(is_promotion(ColorChessPiece.WHITE_PAWN, 52))  # e7

    def test_is_promotion_black_pawn_on_last_rank(self):
        self.assertTrue(is_promotion(ColorChessPiece.BLACK_PAWN, 4))  # e1

    def test_is_promotion_rook_on_last_rank(self):
        self.assertFalse(is_promotion(ColorChessPiece.WHITE_ROOK, 60))  # e8



if __name__ == "__main__":
    unittest.main()
