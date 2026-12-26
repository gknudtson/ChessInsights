import unittest

from parameterized import parameterized

from chess_insights.engine.evaluation import DEFAULT_WEIGHTS, evaluate
from chess_insights.util.enum_chess_piece_type import ChessPieceType
from chess_insights.util.fen import board_from_fen

START = "rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1"
NO_BLACK_QUEEN = "rnb1kbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1"
NO_BLACK_QUEEN_BLACK_TO_MOVE = "rnb1kbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR b KQkq - 0 1"
NO_WHITE_QUEEN = "rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNB1KBNR w KQkq - 0 1"

# White has an extra rook, and it is giving check
BLACK_IN_CHECK = "4k3/8/8/8/8/8/8/4RK2 b - - 0 1"
# Black has an extra rook, and it is giving check
WHITE_IN_CHECK = "4rk2/8/8/8/8/8/8/4K3 w - - 0 1"
# Back rank mates where the side that is mated is 700 ahead in material
BLACK_CHECKMATED = "R5k1/5ppp/7q/8/8/8/8/4K3 b - - 0 1"
WHITE_CHECKMATED = "4k3/8/8/8/8/7Q/5PPP/r5K1 w - - 0 1"


class TestEvaluateMaterial(unittest.TestCase):
    @parameterized.expand([
        ("start_is_equal", START, 0),
        ("black_missing_queen", NO_BLACK_QUEEN, 900),
        ("white_missing_queen", NO_WHITE_QUEEN, -900),
        ("sign_ignores_side_to_move", NO_BLACK_QUEEN_BLACK_TO_MOVE, 900),
    ])
    def test_material_score_is_positive_when_white_is_ahead(self, _, fen, expected):
        assert evaluate(board_from_fen(fen)) == expected

    @parameterized.expand([
        ("pawn", "4k3/8/8/8/8/8/P7/4K3 w - - 0 1", 100),
        ("knight", "4k3/8/8/8/8/8/N7/4K3 w - - 0 1", 300),
        ("bishop", "4k3/8/8/8/8/8/B7/4K3 w - - 0 1", 300),
        ("rook", "4k3/8/8/8/8/8/R7/4K3 w - - 0 1", 500),
        ("queen", "4k3/8/8/8/8/8/Q7/4K3 w - - 0 1", 900),
    ])
    def test_default_weight_of_each_piece(self, _, fen, expected):
        """White has one extra piece, so the score is that piece's weight."""
        assert evaluate(board_from_fen(fen)) == expected

    def test_custom_weights_change_the_score(self):
        weights = {**DEFAULT_WEIGHTS, ChessPieceType.QUEEN: 1000}
        assert evaluate(board_from_fen(NO_BLACK_QUEEN), weights) == 1000


class TestEvaluateCheck(unittest.TestCase):
    @parameterized.expand([
        ("black_in_check", BLACK_IN_CHECK, 550),
        ("white_in_check", WHITE_IN_CHECK, -550),
    ])
    def test_check_bonus_favors_the_side_giving_check(self, _, fen, expected):
        """The score is a rook (500) plus the default check bonus (50)."""
        assert evaluate(board_from_fen(fen)) == expected

    @parameterized.expand([
        ("black_in_check", BLACK_IN_CHECK, 525),
        ("white_in_check", WHITE_IN_CHECK, -525),
    ])
    def test_check_bonus_is_configurable(self, _, fen, expected):
        assert evaluate(board_from_fen(fen), check_bonus=25) == expected


class TestEvaluateCheckmate(unittest.TestCase):
    @parameterized.expand([
        ("black_checkmated", BLACK_CHECKMATED, 100_000),
        ("white_checkmated", WHITE_CHECKMATED, -100_000),
    ])
    def test_checkmate_overrides_material(self, _, fen, expected):
        """The mated side is ahead in material, but the mate decides the score."""
        assert evaluate(board_from_fen(fen)) == expected
