import unittest
import pytest
import time

from parameterized import parameterized
from chess_insights.engine.move_generators import generate_all_moves
from chess_insights.engine.engine import Engine, SearchResult
from chess_insights.game.move import Move
from chess_insights.util.enum_square import Square
from chess_insights.util.fen import board_from_fen, fen_from_board

WHITE_ROOK_WHITE_TO_MOVE = "4k3/8/8/8/8/8/R7/4K3 w - - 0 1"
WHITE_ROOK_BLACK_TO_MOVE = "4k3/8/8/8/8/8/R7/4K3 b - - 0 1"
BLACK_ROOK_BLACK_TO_MOVE = "4k3/r7/8/8/8/8/8/4K3 b - - 0 1"
BLACK_ROOK_WHITE_TO_MOVE = "4k3/r7/8/8/8/8/8/4K3 w - - 0 1"


class TestEngine(unittest.TestCase):
    @pytest.fixture
    def engine(self):
        """Create an instance of the Engine with a fresh board."""
        return Engine()


    def test_engine_move(self):
        """Test if the engine selects a valid move."""
        # Generate all possible moves from the current board state
        engine = Engine()
        candidate_moves = generate_all_moves(engine.board_state)

        # Flatten the list of valid moves
        valid_moves = [Move(origin, target) for targets, _, origin in candidate_moves for target in
                       engine._validate_moves(targets, _, origin)]

        # Ensure that there are valid moves available
        assert len(valid_moves) > 0, "No valid moves were generated!"

        # Get a move from the engine
        selected_move = engine.generate_move().move

        # Ensure the engine returns a Move
        assert isinstance(selected_move, Move), f"Expected a Move, got {type(selected_move)}"

        # Ensure the move is in the list of valid moves
        assert selected_move in valid_moves, f"Engine selected an invalid move: {selected_move}"

# Valid test cases, abbreviated because run time is large for frequent testing
# @parameterized.expand([(1,20), (2,400), (3, 8902), (4, 197281), (5,  4865609), (6, 119060324)])
    @parameterized.expand([(1,20), (2,400), (3,8902), (4, 197281)])
    def test_engine_perft_start(self, depth, expected):
        engine = Engine()
        start_board_state = engine.board_state
        run_time = time.time()
        positions = engine.perft(depth, start_board_state)
        run_time = time.time() - run_time
        print(f"\nRan perft with depth = {depth}. Found: {positions} in {run_time} seconds")
        assert positions == expected, f"Engine perft for depth = {depth} should return {expected}"

#Valid test cases, abbreviated because run time is large for frequent testing
# ([(1,44), (2,1486), (3, 62379), (4, 2103487), (5,  89941194)])
    @parameterized.expand([(1,44), (2,1486), (3,62379)])
    def test_engine_perft(self, depth, expected):
        """
        Tests a well known series of perft talked about at
        https://www.chessprogramming.org/Perft_Results as being good for finding bugs in move
         generation logic.
        """
        engine = Engine()
        start_board_state = board_from_fen("rnbq1k1r/pp1Pbppp/2p5/8/2B5/8/PPP1NnPP/RNBQK2R w KQ - 1 8")
        run_time = time.time()
        positions = engine.perft(depth, start_board_state)
        run_time = time.time() - run_time
        print(f"\nRan perft with depth = {depth}. Found: {positions} in {run_time} seconds")
        assert positions == expected, f"Engine perft for depth = {depth} should return {expected}"

    @parameterized.expand([(1, 14), (2, 191), (3, 2812)])
    def test_engine_perft_en_passant(self, depth, expected):
        """
        Position 3 from https://www.chessprogramming.org/Perft_Results, where some en passant
        captures are illegal because they expose the king along the rank.
        """
        engine = Engine()
        start_board_state = board_from_fen("8/2p5/3p4/KP5r/1R3p1k/8/4P1P1/8 w - - 0 1")
        positions = engine.perft(depth, start_board_state)
        assert positions == expected, f"Engine perft for depth = {depth} should return {expected}"

    @parameterized.expand([(4, 1329), (5, 18135)])
    def test_engine_perft_king_on_last_rank(self, depth, expected):
        """The white king reaches the 8th rank, and the pawn promotes to every piece."""
        engine = Engine()
        start_board_state = board_from_fen("8/P1k5/K7/8/8/8/8/8 w - - 0 1")
        positions = engine.perft(depth, start_board_state)
        assert positions == expected, f"Engine perft for depth = {depth} should return {expected}"


class TestSearchResult(unittest.TestCase):
    def test_search_from_start_at_depth_2(self):
        engine = Engine()
        valid_moves = engine.get_valid_moves()

        result = engine.search(engine.board_state, 2)

        assert isinstance(result, SearchResult)
        assert result.move in valid_moves
        assert result.score == 0
        assert result.depth == 2
        # Depth is in plies, as in perft, so this matches perft(2)
        assert result.positions_evaluated == 400
        assert result.time_searched > 0

    @parameterized.expand([
        ("white_ahead_white_to_move", WHITE_ROOK_WHITE_TO_MOVE, 500),
        ("white_ahead_black_to_move", WHITE_ROOK_BLACK_TO_MOVE, 550),
        ("black_ahead_black_to_move", BLACK_ROOK_BLACK_TO_MOVE, -500),
        ("black_ahead_white_to_move", BLACK_ROOK_WHITE_TO_MOVE, -550),
    ])
    def test_score_is_positive_when_white_is_ahead(self, _, fen, expected):
        """The rook is worth 500. When its side moves last, it ends by giving check (50)."""
        result = Engine().search(board_from_fen(fen), 2)
        assert result.score == expected

    @parameterized.expand([("zero", 0), ("negative", -1)])
    def test_depth_below_1_is_rejected(self, _, depth):
        engine = Engine()
        with pytest.raises(ValueError):
            engine.search(engine.board_state, depth)


class TestSearchDepthIsInPlies(unittest.TestCase):
    @parameterized.expand([(1, 20), (2, 400), (3, 8902)])
    def test_positions_from_start_match_perft(self, depth, expected):
        engine = Engine()
        result = engine.search(engine.board_state, depth)
        assert result.positions_evaluated == expected
        assert result.depth == depth

    def test_default_depth_is_2(self):
        result = Engine().search()
        assert result.depth == 2
        assert result.positions_evaluated == 400

    @parameterized.expand([
        ("white", "4k3/8/8/3q4/8/8/8/3RK3 w - - 0 1", Move(Square.d1.value, Square.d5.value), 500),
        ("black", "3rk3/8/8/8/3Q4/8/8/4K3 b - - 0 1", Move(Square.d8.value, Square.d4.value), -500),
    ])
    def test_takes_free_queen_at_depth_1(self, _, fen, expected_move, expected_score):
        """An odd depth ends with the opponent to move, so this checks the score's sign."""
        result = Engine().search(board_from_fen(fen), 1)
        assert result.move == expected_move
        assert result.score == expected_score


class TestSearchLeavesBoardUnchanged(unittest.TestCase):
    def test_searching_the_engines_own_board(self):
        engine = Engine()
        original = engine.board_state
        fen_before = fen_from_board(original)

        engine.search(original, 2)

        # Same object: the engine was not left on another position
        assert engine.board_state is original
        # Same FEN: the pieces inside that object were not changed
        assert fen_from_board(original) == fen_before

    def test_searching_a_different_board(self):
        """The engine keeps its own board, not the one it was asked to search."""
        engine = Engine()
        original = engine.board_state
        searched = board_from_fen(WHITE_ROOK_WHITE_TO_MOVE)
        searched_fen_before = fen_from_board(searched)

        engine.search(searched, 2)

        assert engine.board_state is original
        assert fen_from_board(searched) == searched_fen_before


class TestSearchGameOver(unittest.TestCase):
    @parameterized.expand([
        ("black_checkmated", "R5k1/5ppp/7q/8/8/8/8/4K3 b - - 0 1", 100_002),
        ("white_checkmated", "4k3/8/8/8/8/7Q/5PPP/r5K1 w - - 0 1", -100_002),
        ("black_stalemated", "7k/5Q2/6K1/8/8/8/8/8 b - - 0 1", 0),
        ("white_stalemated", "8/8/8/8/8/6k1/5q2/7K w - - 0 1", 0),
    ])
    def test_no_legal_moves(self, _, fen, expected_score):
        """Mate scores 100,000 plus the plies left to search, which is 2 here."""
        result = Engine().search(board_from_fen(fen), 2)
        assert result.move is None
        assert result.score == expected_score
        assert result.positions_evaluated == 0

    @parameterized.expand([
        ("white_to_move", "k7/P7/2K5/8/8/8/8/8 w - - 0 1"),
        ("black_to_move", "8/8/8/8/8/2k5/p7/K7 b - - 0 1"),
    ])
    def test_stalemate_during_the_search_is_a_draw(self, _, fen):
        """The extra pawn cannot be kept: every move either loses it or is stalemate."""
        result = Engine().search(board_from_fen(fen), 2)
        assert result.score == 0

    @parameterized.expand([
        ("white", "7k/8/6K1/8/8/8/8/R7 w - - 0 1", Move(Square.a1.value, Square.a8.value), 100_003),
        ("black", "r7/8/8/8/8/6k1/8/7K b - - 0 1", Move(Square.a8.value, Square.a1.value), -100_003),
    ])
    def test_faster_mate_is_preferred(self, _, fen, expected_move, expected_score):
        """Depth 4 also finds mates in 2, but mate in 1 leaves more plies (3) unsearched."""
        result = Engine().search(board_from_fen(fen), 4)
        assert result.move == expected_move
        assert result.score == expected_score


class TestSearchTactics(unittest.TestCase):
    @parameterized.expand([
        ("white_takes_free_queen", "4k3/8/8/3q4/8/8/8/3RK3 w - - 0 1",
         Move(Square.d1.value, Square.d5.value), 500),
        ("black_takes_free_queen", "3rk3/8/8/8/3Q4/8/8/4K3 b - - 0 1",
         Move(Square.d8.value, Square.d4.value), -500),
        ("white_mates_in_1", "6k1/5ppp/8/8/8/8/8/R3K3 w - - 0 1",
         Move(Square.a1.value, Square.a8.value), 100_001),
        ("black_mates_in_1", "r3k3/8/8/8/8/8/5PPP/6K1 b - - 0 1",
         Move(Square.a8.value, Square.a1.value), -100_001),
    ])
    def test_finds_the_only_best_move(self, _, fen, expected_move, expected_score):
        result = Engine().search(board_from_fen(fen), 2)
        assert result.move == expected_move
        assert result.score == expected_score

    @parameterized.expand([
        # The queen would win a pawn but be recaptured by the c6 pawn
        ("defended_pawn", "4k3/8/2p5/3p4/8/8/8/3QK3 w - - 0 1",
         Move(Square.d1.value, Square.d5.value), 700),
        # The rook would win a knight but leave the back rank, allowing mate in 1
        ("white_capture_allows_mate", "4r1k1/n4ppp/8/8/8/8/5PPP/R5K1 w - - 0 1",
         Move(Square.a1.value, Square.a7.value), -300),
        ("black_capture_allows_mate", "r5k1/5ppp/8/8/8/8/N4PPP/4R1K1 b - - 0 1",
         Move(Square.a8.value, Square.a2.value), 300),
    ])
    def test_rejects_a_tempting_capture(self, _, fen, bad_move, expected_score):
        """expected_score is what the best move scores, so a worse choice also fails."""
        result = Engine().search(board_from_fen(fen), 2)
        assert result.move != bad_move
        assert result.score == expected_score


class TestSearchPicksRandomlyBetweenTies(unittest.TestCase):
    def test_every_tied_move_is_chosen_and_no_worse_move_is(self):
        """Either rook mates on the back rank, so both moves are equally good.

        A fair choice misses one of them in 30 searches about 1 time in 500 million.
        """
        position = board_from_fen("6k1/5ppp/8/8/8/8/8/R2RK3 w - - 0 1")
        chosen = {Engine().search(position, 2).move for _ in range(30)}
        assert chosen == {
            Move(Square.a1.value, Square.a8.value),
            Move(Square.d1.value, Square.d8.value),
        }


class TestGenerateMove(unittest.TestCase):
    def test_plays_the_best_move_from_search(self):
        """White can take a free queen, so a random legal move would usually fail this."""
        engine = Engine(board_from_fen("4k3/8/8/3q4/8/8/8/3RK3 w - - 0 1"))
        assert engine.generate_move().move == Move(Square.d1.value, Square.d5.value)

    def test_searches_2_plies(self):
        """At 1 ply the engine would still play legal moves, but miss the opponent's reply."""
        result = Engine().generate_move()
        assert result.depth == 2
        assert result.positions_evaluated == 400

    @parameterized.expand([
        ("black_checkmated", "R5k1/5ppp/7q/8/8/8/8/4K3 b - - 0 1"),
        ("white_checkmated", "4k3/8/8/8/8/7Q/5PPP/r5K1 w - - 0 1"),
        ("black_stalemated", "7k/5Q2/6K1/8/8/8/8/8 b - - 0 1"),
        ("white_stalemated", "8/8/8/8/8/6k1/5q2/7K w - - 0 1"),
    ])
    def test_raises_when_there_are_no_legal_moves(self, _, fen):
        engine = Engine(board_from_fen(fen))
        with pytest.raises(ValueError, match="no legal moves"):
            engine.generate_move()
