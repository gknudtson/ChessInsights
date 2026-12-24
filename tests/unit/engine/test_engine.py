import unittest
import pytest
import time

from parameterized import parameterized
from chess_insights.engine.move_generators import generate_all_moves
from chess_insights.engine.engine import Engine
from chess_insights.game.move import Move
from chess_insights.util.fen import board_from_fen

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
        selected_move = engine.generate_move()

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
