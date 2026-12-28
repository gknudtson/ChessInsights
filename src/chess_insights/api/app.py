import redis, os, logging
from flask import Flask, render_template, request, jsonify, redirect, url_for, session

from flask_session import Session
from dotenv import load_dotenv

from chess_insights.engine.engine import Engine
from chess_insights.engine.move_generators import generate_all_moves
from chess_insights.game.chess_board import ChessBoard
from chess_insights.util.enum_game_status import GameStatus
from chess_insights.util.enum_square import Square
from chess_insights.util.fen import fen_from_board, board_from_fen
from chess_insights.util.flask_session_JSON_serializer import FlaskSessionJSONSerializer
from chess_insights.api.vite import vite_asset
from chess_insights.util.chessground import moves_to_dests
from chess_insights.util.search_stats import search_result_to_stats

app = Flask(__name__)
app.jinja_env.globals['vite_asset'] = vite_asset
class Suppress304Filter(logging.Filter):
    def filter(self, record):
        return '304' not in record.getMessage()

logging.getLogger('werkzeug').addFilter(Suppress304Filter())

# Configure Flask-Session
load_dotenv()
app.config["SECRET_KEY"] = os.getenv("SECRET_KEY")
app.config["SESSION_TYPE"] = "redis"
app.config["SESSION_PERMANENT"] = False
app.config["SESSION_USE_SIGNER"] = True

app.config["SESSION_REDIS"] = redis.Redis(
    host=os.getenv("REDIS_HOST"),
    port=int(os.getenv("REDIS_PORT")),
    username=os.getenv("REDIS_USERNAME"),
    password=os.getenv("REDIS_PASSWORD"),
    decode_responses=True,
)

Session(app)
app.session_interface.serializer = FlaskSessionJSONSerializer()


def get_game():
    fen = session.get("fen")
    pgn = session.get("pgn", "")
    board = board_from_fen(fen) if fen else ChessBoard().board_state
    return ChessBoard(board_state=board, pgn=pgn)


def set_game(chess_game):
    session["fen"] = fen_from_board(chess_game.board_state)
    session["pgn"] = chess_game.pgn


def get_state_response(chess_game: ChessBoard):
    """Standard  server response containing board information."""
    game_status = chess_game.check_game_status(chess_game.board_state)
    valid_moves = chess_game.get_valid_moves()
    return {
        "status": 'ok' if game_status == GameStatus.ONGOING else 'game_over',
        "fen": fen_from_board(chess_game.board_state),
        "dests": moves_to_dests(valid_moves),
        "color": 'white' if chess_game.board_state.is_whites_turn else 'black',
        'game_status': game_status.value,
        'pgn': chess_game.pgn,
    }


def execute_move(from_square,
                 to_square,
                 promotion=None
                 ):
    """Helper function to execute a move and return the response JSON."""
    chess_game = get_game()

    try:
        chess_game.move_piece(from_square, to_square, promotion)
        set_game(chess_game)
        history = session.get("history", [])
        history.append((fen_from_board(chess_game.board_state), chess_game.pgn))
        session["history"] = history
        return get_state_response(chess_game)

    except Exception as e:
        return {
            'error': str(e), 'fen': fen_from_board(chess_game.board_state),
            'pgn': chess_game.pgn
        }, 400


@app.route('/', methods=['GET'])
def home():
    return render_template('home.html')


@app.route('/about', methods=['GET'])
def about():
    return render_template('about.html')


@app.route('/play', methods=['GET'])
def play():
    """Render the play page with the current board state."""
    return render_template('play.html', fen=session.get("fen"))


@app.route('/game', methods=['GET'])
def game():
    chess_game = get_game()
    state = get_state_response(chess_game)
    return render_template(
        'game.html',
        fen=state['fen'],
        pgn=state['pgn'],
        dests=state['dests'],
        color=state['color'],
        game_status=state['game_status'],
    )


@app.route('/start_game', methods=['POST'])
def start_game():
    data = request.get_json()
    side = data.get('side', 'white')

    chess_game = ChessBoard()
    result = None
    if side == 'black':
        # The engine plays White, so it makes the first move
        engine = Engine(board_state=chess_game.board_state)
        result = engine.generate_move()
        move = result.move
        chess_game.move_piece(move.origin, move.target, move.promotion)

    set_game(chess_game)
    session["history"] = [(fen_from_board(chess_game.board_state), "")]
    response = get_state_response(chess_game)
    response['color'] = side
    if result is not None:
        response['stats'] = search_result_to_stats(result)
    return response


@app.route('/move', methods=['POST'])
def move():
    """Validate and execute a move."""
    chess_game = get_game()
    data = request.get_json()

    try:
        from_square = Square[data.get('fromSquare')].value
        to_square = Square[data.get('toSquare')].value
        response = execute_move(from_square, to_square)
        return response

    except KeyError as e:
        return jsonify({
            'error': f'Invalid move data: {str(e)}',
            'fen': fen_from_board(chess_game.board_state),
        }), 400
    except ValueError as e:
        return jsonify({
            'error': f'Illegal move attempted: {str(e)}',
            'fen': fen_from_board(chess_game.board_state),
        }), 400
    except Exception as e:
        return jsonify({
            'error': f'Unexpected error: {str(e)}',
            'fen': fen_from_board(chess_game.board_state),
        }), 500


@app.route('/end_game', methods=['POST'])
def end_game():
    """Display appropriate end-game message and reset the game."""
    chess_game = get_game()
    game_status = chess_game.check_game_status(chess_game.board_state)

    if game_status == GameStatus.ONGOING:
        return jsonify({'message': 'Game is still ongoing.',
                        'fen': fen_from_board(chess_game.board_state)}), 400

    # Reset the game
    chess_game = ChessBoard()
    return jsonify({'message': f'Game over: {game_status.value}. New game started.',
                    'fen': fen_from_board(chess_game.board_state)})


@app.route('/engine_move', methods=['GET'])
def engine_move():
    """Get engine move and execute it."""
    chess_game = get_game()
    try:
        engine = Engine(board_state=chess_game.board_state)
        # Get the engine's move, along with the details of the search
        result = engine.generate_move()
        move = result.move
        # Execute the move
        response = execute_move(move.origin, move.target, move.promotion)
        # execute_move returns a dict on success and a (dict, 400) tuple on failure
        if isinstance(response, dict):
            response["stats"] = search_result_to_stats(result)
        return response

    except Exception as e:
        return jsonify({
            'error': f'Unexpected error: {str(e)}',
            'fen': fen_from_board(chess_game.board_state)
        }), 500


@app.route('/set_fen', methods=['POST'])
def set_fen():
    try:
        fen = request.get_json().get('fen')

        # Validate FEN before setting the board
        if not fen or len(fen.split()) != 6:
            return jsonify(
                {'error': 'Invalid FEN format', 'fen': fen}), 400

        chess_game = ChessBoard(fen)
        set_game(chess_game)
        return redirect(url_for('game'))
    except Exception as e:
        return jsonify({'error': f'Unexpected error: {str(e)}',
                        'fen': fen_from_board(chess_game.board_state)}), 500


@app.route('/undo')
def undo():
    history = session.get("history", [])
    if len(history) <= 1:
        return jsonify({"error": "No moves to undo"}), 400
    history = history[:-2]
    fen, pgn = history[-1]
    chess_game = ChessBoard(fen)
    chess_game.pgn = pgn
    session["history"] = history

    set_game(chess_game)
    valid_moves = chess_game.get_valid_moves()
    return {
        "status": "ok",
        "fen": fen,
        "pgn": pgn,
        "dests": moves_to_dests(valid_moves),
    }


if __name__ == '__main__':
    app.run(debug=True)
