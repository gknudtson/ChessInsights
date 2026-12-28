import unittest

from chess_insights.engine.engine import SearchResult
from chess_insights.game.move import Move
from chess_insights.util.enum_square import Square
from chess_insights.util.search_stats import search_result_to_stats


def make_result(score: int) -> SearchResult:
    """Build a SearchResult where only the score matters."""
    return SearchResult(
        move=Move(Square.e2.value, Square.e4.value),
        score=score,
        depth=1,
        positions_evaluated=400,
        time_searched=0.5,
    )


class TestSearchStats(unittest.TestCase):
    def test_converts_every_field(self):
        result = SearchResult(
            move=Move(Square.e2.value, Square.e4.value),
            score=-250,
            depth=3,
            positions_evaluated=400,
            time_searched=0.0316,
        )
        self.assertEqual(search_result_to_stats(result), {
            "depth": 3,
            "positions": 400,
            "score": -250,
            "is_mate": False,
            "time_ms": 32,
        })

    def test_is_mate_is_true_for_checkmate_scores(self):
        # Literal scores, so the test does not repeat the function's own calculation
        for score in (100_000, -100_000, 100_001, -100_001):
            with self.subTest(score=score):
                self.assertIs(search_result_to_stats(make_result(score))["is_mate"], True)

    def test_is_mate_is_false_for_ordinary_scores(self):
        for score in (0, 500, -500):
            with self.subTest(score=score):
                self.assertIs(search_result_to_stats(make_result(score))["is_mate"], False)


if __name__ == "__main__":
    unittest.main()
