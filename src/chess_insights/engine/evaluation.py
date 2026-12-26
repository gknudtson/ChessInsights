from chess_insights.game.board_state import BoardState
from chess_insights.game.chess_board import ChessBoard
from chess_insights.util.enum_chess_piece_type import ChessPieceType, get_pieces_by_color, Color

# Piece values in centipawns (100 = one pawn). The king is 0 because it can never be
# captured, so it is always on the board for both sides.
DEFAULT_WEIGHTS = {
    ChessPieceType.PAWN: 100,
    ChessPieceType.KNIGHT: 300,
    ChessPieceType.BISHOP: 300,
    ChessPieceType.ROOK: 500,
    ChessPieceType.QUEEN: 900,
    ChessPieceType.KING: 0
}

# Far larger than any possible material total, so checkmate always decides the score
CHECKMATE_SCORE = 100_000


def evaluate(
        board_state: BoardState,
        weights: dict[ChessPieceType, int] | None = None,
        check_bonus: int = 50
) -> int:
    """Return the score of a position in centipawns: material, check and checkmate.

    A positive score always means White is ahead, no matter whose turn it is.
    weights maps each ChessPieceType to its value and defaults to DEFAULT_WEIGHTS.
    check_bonus is awarded to the side giving check. Checkmate returns a fixed score that
    ignores material. Stalemate is not detected here, to avoid generating moves for every
    position, so a stalemate on the last ply of a search gets its material score.
    """
    if weights is None:
        weights = DEFAULT_WEIGHTS

    color = Color.WHITE if board_state.is_whites_turn else Color.BLACK
    # Being in check is bad for the side to move, so the score moves toward the other side
    sign = -1 if board_state.is_whites_turn else 1

    evaluation = 0
    if ChessBoard.is_king_in_check(board_state, color):
        # Finding legal moves is slow, so only do it once we know the king is in check
        if not ChessBoard(board_state=board_state).get_valid_moves():
            return sign * CHECKMATE_SCORE
        evaluation += sign * check_bonus

    # White material adds to the score and Black material subtracts from it
    white_pieces = get_pieces_by_color(Color.WHITE)
    black_pieces = get_pieces_by_color(Color.BLACK)

    for piece in white_pieces:
        # Each set bit in a bitboard is one piece, so counting bits counts pieces
        num_of_pieces = board_state.piece_locations[piece].board.bit_count()
        evaluation += weights[piece.piece_type] * num_of_pieces

    for piece in black_pieces:
        num_of_pieces = board_state.piece_locations[piece].board.bit_count()
        evaluation -= weights[piece.piece_type] * num_of_pieces

    return evaluation
