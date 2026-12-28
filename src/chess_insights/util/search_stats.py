from chess_insights.engine.engine import SearchResult
from chess_insights.engine.evaluation import CHECKMATE_SCORE


def search_result_to_stats(result: SearchResult) -> dict:
    """Convert a SearchResult into the stats sent to the front end.

    score is positive when White is ahead, and time_ms is in whole milliseconds.
    """
    return {
        "depth": result.depth,
        "positions": result.positions_evaluated,
        "score": result.score,
        # A mate found with plies left scores more than CHECKMATE_SCORE, and Black's are negative
        "is_mate": abs(result.score) >= CHECKMATE_SCORE,
        "time_ms": round(result.time_searched * 1000),
    }
