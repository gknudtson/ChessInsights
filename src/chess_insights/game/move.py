from dataclasses import dataclass

from chess_insights.util.enum_chess_piece_type import ChessPieceType


@dataclass(frozen=True)
class Move:
    origin: int
    target: int
    promotion: ChessPieceType | None = None
