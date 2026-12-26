from chess_insights.game.board_state import BoardState
from chess_insights.util.enum_chess_piece_type import ChessPieceType, get_pieces_by_color, Color
from chess_insights.game.chess_board import ChessBoard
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


def evaluate(
        board_state: BoardState,
        weights: dict[ChessPieceType, int]=None,
        check_bonus: int=50
) -> int:
    """Return the material score of a position in centipawns.

    A positive score always means White is ahead, no matter whose turn it is.
    weights maps each ChessPieceType to its value and defaults to DEFAULT_WEIGHTS.
    """
    if weights is None:
        weights = DEFAULT_WEIGHTS
    white_pieces = get_pieces_by_color(Color.WHITE)
    black_pieces = get_pieces_by_color(Color.BLACK)

    # White material adds to the score and Black material subtracts from it
    evaluation = 0
    for piece in white_pieces:
        # Each set bit in a bitboard is one piece, so counting bits counts pieces
        num_of_pieces = board_state.piece_locations[piece].board.bit_count()
        evaluation += weights[piece.piece_type] * num_of_pieces

    for piece in black_pieces:
        num_of_pieces = board_state.piece_locations[piece].board.bit_count()
        evaluation -= weights[piece.piece_type] * num_of_pieces
    if ChessBoard.is_king_in_check(board_state, Color.WHITE):
        evaluation -= check_bonus
    if ChessBoard.is_king_in_check(board_state, Color.BLACK):
        evaluation += check_bonus
    return evaluation

    return evaluation