import unittest
from dataclasses import replace

from parameterized import parameterized

from chess_insights.game.chess_board import ChessBoard
from chess_insights.util.enum_chess_piece_type import ColorChessPiece, ChessPieceType, Color
from chess_insights.engine.bitboard import BitBoard
from chess_insights.util.enum_game_status import GameStatus
from chess_insights.util.enum_square import Square


class TestChessBoard(unittest.TestCase):
    def setUp(self):
        """Initialize a new ChessBoard before each test."""
        self.chess_board = ChessBoard()

    # Test Utility Functions (Moved out of ChessBoard class)
    def is_square_occupied(self, square: int) -> bool:
        return (self.chess_board.board_state.piece_locations[ColorChessPiece.ALL_PIECES].board &
                (1 << square)) != 0

    def is_piece_on_square(self, piece: ColorChessPiece, square: int) -> bool:
        piece_locations = self.chess_board.board_state.piece_locations.get(piece, BitBoard()).board
        return (piece_locations & (1 << square)) != 0

    def get_piece_locations(self, piece: ColorChessPiece) -> BitBoard:
        return self.chess_board.board_state.piece_locations.get(piece, None)

    def get_castling_rights(self) -> int:
        return self.chess_board.board_state.castling_rights

    def is_whites_turn(self) -> bool:
        return self.chess_board.board_state.is_whites_turn

    def test_is_whites_turn(self):
        """Ensure that the turn-tracking logic works correctly."""
        self.assertIsInstance(self.is_whites_turn(), bool)

    def test_get_piece_locations_returns_BitBoard(self):
        """Ensure get_piece_locations() returns a BitBoard object."""
        self.assertIsInstance(self.get_piece_locations(ColorChessPiece.WHITE_PAWN), BitBoard)

    def test_is_square_occupied(self):
        """Check if a square is properly detected as occupied."""
        self.assertFalse(self.is_square_occupied(Square.e4.value))
        self.assertTrue(self.is_square_occupied(Square.e2.value))

    def test_is_piece_on_square(self):
        """Verify if a specific piece is detected at a square."""
        square = Square.e4.value
        self.chess_board = ChessBoard(
            board_state=self.chess_board._generate_move_board_state(Square.e2.value, square))
        self.assertTrue(self.is_piece_on_square(ColorChessPiece.WHITE_PAWN, square))

    def test_find_piece_on_square(self):
        """Ensure `get_piece_on_square()` correctly identifies the piece type."""
        square = Square.c3.value
        new_board = ChessBoard(board_state=self.chess_board._generate_move_board_state(Square.c2.value, square))
        self.assertEqual(new_board.get_piece_on_square(square), ColorChessPiece.WHITE_PAWN)

    def test_get_castling_rights(self):
        """Ensure the castling rights are correct at game start."""
        self.assertEqual(self.get_castling_rights(), 0b1111)

    def test_castling_rights_update(self):
        """Ensure castling rights update when moving a rook."""
        board = ChessBoard("1k6/8/8/8/8/8/8/R3K2R w KQ - 0 1")
        new_board = ChessBoard(
            board_state=board._generate_move_board_state(Square.h1.value, Square.h2.value))  # Move white rook
        self.assertEqual(new_board.board_state.castling_rights, 0b0100)

    @parameterized.expand([
        (Square.e2.value, [Square.e3.value, Square.e4.value]),  # Pawn move
        (Square.g1.value, [Square.f3.value, Square.h3.value]),  # Knight move
    ])
    def test_get_moves(self, square, expected_moves):
        """Check move generation for different pieces."""
        moves = self.chess_board.get_moves(square)
        self.assertEqual(set(moves), set(expected_moves))

    def test_get_moves_with_collision(self):
        """Ensure move generation respects collisions with other pieces."""
        expected_moves = [Square.d2.value, Square.d3.value]
        board = ChessBoard("rnbqkbnr/ppp1pppp/8/3p4/3P4/8/PPP1PPPP/RNBQKBNR w KQkq - 0 2")
        moves = board.get_moves(Square.d1.value)  # Queen
        self.assertNotIn(set(expected_moves), set(moves))

    def test_pawn_capture(self):
        """Ensure pawns can capture diagonally but not move sideways."""
        board = ChessBoard("rnbqkbnr/ppp1pppp/8/3p4/4P3/8/PPPP1PPP/RNBQKBNR w KQkq - 0 2")
        self.chess_board = ChessBoard(
            board_state=board._generate_move_board_state(Square.e4.value, Square.d5.value))
        self.assertTrue(self.is_piece_on_square(ColorChessPiece.WHITE_PAWN, Square.d5.value))
        self.assertFalse(self.is_piece_on_square(ColorChessPiece.BLACK_PAWN, Square.d5.value))

    def test_en_passant(self):
        """Test en passant capture logic."""
        board = ChessBoard("rnbqkbnr/ppp1p1pp/8/3pPp2/8/8/PPPP1PPP/RNBQKBNR w KQkq f6 0 3")
        self.chess_board = ChessBoard(
            board_state=board._generate_move_board_state(Square.e5.value, Square.f6.value))
        self.assertTrue(self.is_piece_on_square(ColorChessPiece.WHITE_PAWN, Square.f6.value))
        self.assertFalse(self.is_piece_on_square(ColorChessPiece.BLACK_PAWN, Square.f5.value))

    def test_en_passant_captures_checking_pawn(self):
        board = ChessBoard("4k3/8/8/3pP3/4K3/8/8/8 w - d6 0 1")
        self.assertIn(Square.d6.value, board.get_moves(Square.e5.value))

    def test_en_passant_cannot_expose_king_on_rank(self):
        """Both pawns leave the rank, so the b4 rook would attack the king on h4."""
        board = ChessBoard("8/2p5/3p4/KP5r/1R2Pp1k/8/6P1/8 b - e3 0 1")
        self.assertNotIn(Square.e3.value, board.get_moves(Square.f4.value))

    def test_non_pawn_on_en_passant_square_does_not_capture(self):
        """A knight moving to e3 leaves the e4 pawn in place, still checking the king on d5."""
        board = ChessBoard("8/8/8/3k4/4P1n1/8/8/7K b - e3 0 1")
        self.assertNotIn(Square.e3.value, board.get_moves(Square.g4.value))

    @parameterized.expand([
        ("on_last_rank", "K7/8/8/8/8/8/8/7k w - - 0 1", Square.a8,
         [Square.a7, Square.b7, Square.b8]),
        ("moving_to_last_rank", "8/K7/8/8/8/8/8/7k w - - 0 1", Square.a7,
         [Square.a6, Square.b6, Square.b7, Square.a8, Square.b8]),
    ])
    def test_white_king_moves_near_last_rank(self, _, fen, origin, targets):
        """Checking the king's safety on the 8th rank should not overflow the bitboard."""
        moves = ChessBoard(fen).get_moves(origin.value)
        self.assertCountEqual(moves, [target.value for target in targets])

    def test_castling_kingside(self):
        """Ensure kingside castling works correctly."""
        self.chess_board = ChessBoard("r3k2r/8/8/8/8/8/8/R3K2R w KQkq - 0 1")
        new_board = ChessBoard(
            board_state=self.chess_board._generate_move_board_state(Square.e1.value, Square.g1.value))
        self.assertEqual(new_board.get_piece_on_square(Square.g1.value), ColorChessPiece.WHITE_KING)
        self.assertEqual(new_board.get_piece_on_square(Square.f1.value), ColorChessPiece.WHITE_ROOK)

    def test_castling_queenside(self):
        """Ensure queenside castling works correctly."""
        self.chess_board = ChessBoard("r3k2r/8/8/8/8/8/8/R3K2R w KQkq - 0 1")
        new_board = ChessBoard(
            board_state=self.chess_board._generate_move_board_state(Square.e1.value, Square.c1.value))
        self.assertEqual(new_board.get_piece_on_square(Square.c1.value), ColorChessPiece.WHITE_KING)
        self.assertEqual(new_board.get_piece_on_square(Square.d1.value), ColorChessPiece.WHITE_ROOK)

    def test_get_moves_empty_square(self):
        """Ensure no moves are returned for an empty square."""
        moves = self.chess_board.get_moves(Square.e4.value)
        self.assertEqual(moves, [])

    def test_check_detection(self):
        """Ensure the game recognizes check."""
        self.chess_board = ChessBoard("r3k2r/8/8/8/8/4Q3/8/R3K2R b KQkq - 0 1")
        expected_moves = [61, 59, 51, 53]
        king_moves = self.chess_board.get_moves(Square.e8.value)
        self.assertEqual(set(king_moves), set(expected_moves))

    def test_checkmate_detection(self):
        """Ensure checkmate is correctly detected."""
        self.chess_board = ChessBoard(
            "r1bk1Qnr/p1pp2pp/np6/4p3/2B1P3/8/PPPP1PPP/RNB1K1NR b KQ - 0 4")
        king_moves = self.chess_board.get_moves(Square.e8.value)
        self.assertEqual(set(king_moves), set())  # King should be checkmated

    def test_check_get_game_status(self):
        """Ensure checkmate is correctly detected."""
        self.chess_board = ChessBoard(
            "rnbqkb1r/ppp2Qpp/3p1n2/4p3/2B1P3/8/PPPP1PPP/RNB1K1NR b KQkq - 0 4")
        status = self.chess_board.check_game_status(self.chess_board.board_state)
        self.assertEqual(status, GameStatus.CHECKMATE)

    def test_initial_board_setup(self):
        """Ensure that all pieces are correctly positioned at game start."""
        expected_positions = {
            Square.a1.value: ColorChessPiece.WHITE_ROOK,
            Square.b1.value: ColorChessPiece.WHITE_KNIGHT,
            Square.c1.value: ColorChessPiece.WHITE_BISHOP,
            Square.d1.value: ColorChessPiece.WHITE_QUEEN,
            Square.e1.value: ColorChessPiece.WHITE_KING,
            Square.f1.value: ColorChessPiece.WHITE_BISHOP,
            Square.g1.value: ColorChessPiece.WHITE_KNIGHT,
            Square.h1.value: ColorChessPiece.WHITE_ROOK,
            Square.a2.value: ColorChessPiece.WHITE_PAWN,
            Square.h2.value: ColorChessPiece.WHITE_PAWN,
            Square.a8.value: ColorChessPiece.BLACK_ROOK,
            Square.e8.value: ColorChessPiece.BLACK_KING
        }

        for square, expected_piece in expected_positions.items():
            self.assertEqual(self.chess_board.get_piece_on_square(square), expected_piece)

    def test_invalid_move(self):
        """Ensure an invalid move raises an error."""
        with self.assertRaises(ValueError):
            self.chess_board._generate_move_board_state(Square.e2.value,
                                                        Square.e5.value)  # Pawn can't jump 3 squares

    def test_piece_movement(self):
        """Ensure moving a piece updates the board state correctly."""
        new_board = ChessBoard(
            board_state=self.chess_board._generate_move_board_state(Square.e2.value, Square.e4.value)
        )
        self.assertEqual(new_board.get_piece_on_square(Square.e4.value), ColorChessPiece.WHITE_PAWN)
        self.assertIsNone(new_board.get_piece_on_square(Square.e2.value))

    def test_capture_piece(self):
        """Ensure capturing a piece removes it from the board."""
        board = ChessBoard("rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1")
        board = ChessBoard(board_state=board._generate_move_board_state(Square.e2.value, Square.e4.value))
        board = ChessBoard(board_state=board._generate_move_board_state(Square.d7.value, Square.d5.value))
        board = ChessBoard(board_state=board._generate_move_board_state(Square.e4.value, Square.d5.value))

        self.assertEqual(board.get_piece_on_square(Square.d5.value), ColorChessPiece.WHITE_PAWN)
        self.assertIsNone(board.get_piece_on_square(Square.e4.value))

    def test_pawn_promotion(self):
        """Ensure pawns promote correctly."""
        board = ChessBoard("8/4P3/8/8/8/8/8/k6K w - - 0 1")
        new_board = ChessBoard(board_state=board._generate_move_board_state(Square.e7.value, Square.e8.value))
        self.assertEqual(new_board.get_piece_on_square(Square.e8.value),
                         ColorChessPiece.WHITE_QUEEN)

    def test_pawn_promotion_to_knight(self):
        """Ensure the chosen promotion piece is used instead of a queen."""
        board = ChessBoard("8/4P3/8/8/8/8/8/k6K w - - 0 1")
        board.move_piece(Square.e7.value, Square.e8.value, ChessPieceType.KNIGHT)
        self.assertEqual(board.get_piece_on_square(Square.e8.value), ColorChessPiece.WHITE_KNIGHT)

    def test_pawn_promotion_with_capture(self):
        """Ensure a pawn can capture and promote in the same move."""
        board = ChessBoard("3r4/4P3/8/8/8/8/8/k6K w - - 0 1")
        board.move_piece(Square.e7.value, Square.d8.value, ChessPieceType.KNIGHT)
        self.assertEqual(board.get_piece_on_square(Square.d8.value), ColorChessPiece.WHITE_KNIGHT)
        self.assertEqual(board.board_state.piece_locations[ColorChessPiece.BLACK_ROOK].board, 0)

    @parameterized.expand([("king", ChessPieceType.KING), ("pawn", ChessPieceType.PAWN)])
    def test_pawn_promotion_rejects_invalid_piece(self, _, promotion_piece):
        """Ensure an invalid promotion piece is rejected and the pawn stays put."""
        board = ChessBoard("8/4P3/8/8/8/8/8/k6K w - - 0 1")
        # Match the message so an unrelated "invalid move" ValueError can't pass this test
        with self.assertRaisesRegex(ValueError, "(?i)promot"):
            board.move_piece(Square.e7.value, Square.e8.value, promotion_piece)
        self.assertEqual(board.get_piece_on_square(Square.e7.value), ColorChessPiece.WHITE_PAWN)

    def test_pawn_promotion_none_gives_queen(self):
        """Ensure an explicit None on a promotion still gives a queen."""
        board = ChessBoard("8/4P3/8/8/8/8/8/k6K w - - 0 1")
        board.move_piece(Square.e7.value, Square.e8.value, None)
        self.assertEqual(board.get_piece_on_square(Square.e8.value), ColorChessPiece.WHITE_QUEEN)

    def test_non_promotion_accepts_none(self):
        """Ensure an ordinary move works when promotion is None."""
        self.chess_board.move_piece(Square.e2.value, Square.e4.value, None)
        self.assertTrue(self.is_piece_on_square(ColorChessPiece.WHITE_PAWN, Square.e4.value))

    @parameterized.expand([
        ("pawn_knight", Square.e6, Square.e7, ChessPieceType.KNIGHT),
        ("pawn_queen", Square.e6, Square.e7, ChessPieceType.QUEEN),
        ("rook_to_last_rank", Square.b7, Square.b8, ChessPieceType.QUEEN),
    ])
    def test_non_promotion_rejects_promotion_piece(self, _, origin, target, promotion_piece):
        """Ensure a promotion piece is only accepted when a pawn reaches the last rank."""
        board = ChessBoard("8/1R6/4P3/8/8/8/8/k6K w - - 0 1")
        with self.assertRaisesRegex(ValueError, "(?i)promot"):
            board.move_piece(origin.value, target.value, promotion_piece)

    def test_en_passant_failure(self):
        """Ensure en passant cannot be performed when conditions are not met."""
        self.chess_board = ChessBoard("rnbqkbnr/pppp1ppp/8/4pP2/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 3")
        with self.assertRaises(ValueError):
            self.chess_board = ChessBoard(
                board_state=self.chess_board._generate_move_board_state(Square.f5.value, Square.e6.value))

        self.assertFalse(self.is_piece_on_square(ColorChessPiece.WHITE_PAWN, Square.e6.value))
        self.assertTrue(self.is_piece_on_square(ColorChessPiece.BLACK_PAWN, Square.e5.value))

    def test_stalemate_detection(self):
        """Ensure stalemate is correctly detected."""
        board = ChessBoard("7k/5Q2/8/8/8/8/8/7K b - - 4 3")
        self.assertEqual(board.check_game_status(board.board_state), GameStatus.STALEMATE)

    def test_fifty_move_rule_draw(self):
        """Ensure the 50-move rule results in a draw."""
        board_state = self.chess_board.board_state
        board_state = replace(board_state, fifty_move_rule=50)
        new_board = ChessBoard(board_state=board_state)
        self.assertEqual(new_board.check_game_status(new_board.board_state),
                         GameStatus.DRAW_50_MOVE)


if __name__ == "__main__":
    unittest.main()
