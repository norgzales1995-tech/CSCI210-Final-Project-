#edited for educational purpose by Noriel jae Gonzales
"""
Flask Rock-Paper-Scissors Game - RESTful API Tutorial
=====================================================

This application demonstrates RESTful API principles:
1. Resource-based URLs (/api/game, /api/game/play, /api/leaderboard)
2. HTTP methods (GET, POST)
3. Stateless communication (handled via server-side session/global state in this example)
4. JSON responses
5. Proper HTTP status codes

Edited version for project purpose by Noriel Jae Gonzales
"""

from flask import Flask, jsonify, request, render_template
import random
from datetime import datetime

app = Flask(__name__)

#  PERSISTENT STORAGE 
players_db = {}  # {player_name: total_lifetime_score}

#  GAME STATE
game_state = {
    'rounds_played': 0,
    'player_a': None,
    'player_b': None,
    'game_over': False,
    'winner': None,
    'round_history': [],
    'scores': {}
}

MAX_ROUNDS = 10
CHOICES = ['rock', 'paper', 'scissors']
WINNING_MOVES = {'rock': 'scissors', 'scissors': 'paper', 'paper': 'rock'}

# HELPER LOGIC
def determine_round_winner(choice_a, choice_b, player_a_name, player_b_name):
    if choice_a == choice_b: return 'tie'
    if WINNING_MOVES[choice_a] == choice_b: return player_a_name
    else: return player_b_name

def reset_game_state():
    global game_state
    game_state = {
        'rounds_played': 0, 'player_a': None, 'player_b': None, 
        'game_over': False, 'winner': None, 'round_history': [], 
        'scores': {}
    }

def determine_round_winner(choice_a, choice_b, player_a_name, player_b_name):
    if choice_a == choice_b:
        return 'tie'
    if WINNING_MOVES[choice_a] == choice_b:
        return player_a_name
    else:
        return player_b_name

def reset_game_state():
    """Resets only the current match, NOT the lifetime players_db."""
    global game_state
    game_state = {
        'rounds_played': 0,
        'player_a': None,
        'player_b': None,
        'game_over': False,
        'winner': None,
        'round_history': [],
        'scores': {}
    }

# ROUTES

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/player/register', methods=['POST'])
def register_player():
    """Creates a new player resource if they don't exist."""
    data = request.get_json()
    
    # Validation: Ensure data exists and 'name' key is provided
    if not data or 'name' not in data:
        return jsonify({"error": "Malformed request. 'name' field is required."}), 400
        
    player_name = data.get('name', '').strip()

    # Validation: Reject empty or whitespace-only names
    if not player_name:
        return jsonify({"error": "Player name cannot be empty."}), 400

    # Idempotency: Return success if player is already registered
    if player_name in players_db:
        return jsonify({
            "message": f"Player '{player_name}' is already in the database.",
            "status": "existing"
        }), 200

    # Resource Creation
    players_db[player_name] = 0
    return jsonify({
        "message": f"Player '{player_name}' registered successfully.",
        "status": "created"
    }), 201

@app.route('/api/game/start', methods=['POST'])
def start_game():
    global game_state
    data = request.get_json()
    p1 = data.get('player_a_name')
    p2 = data.get('player_b_name')

    if not all([p1, p2]) or p1 not in players_db or p2 not in players_db:
        return jsonify({"error": "Both players must be registered first"}), 400
    
    if p1 == p2:
        return jsonify({"error": "Players must have different names"}), 400

    reset_game_state()
    game_state['player_a'] = p1
    game_state['player_b'] = p2
    game_state['scores'] = {p1: 0, p2: 0}

    return jsonify({"message": "Game started", "state": game_state}), 200

@app.route('/api/game/play_round', methods=['POST'])
def play_round_endpoint():
    global game_state
    if game_state['game_over']:
        return jsonify({'error': 'Game over. Start a new game.'}), 400
    
    if not game_state['player_a']:
        return jsonify({'error': 'Game not initialized.'}), 400

    # Simulate choices
    choice_a = random.choice(CHOICES)
    choice_b = random.choice(CHOICES)
    p1, p2 = game_state['player_a'], game_state['player_b']
    
    winner_name = determine_round_winner(choice_a, choice_b, p1, p2)
    
    if winner_name != 'tie':
        game_state['scores'][winner_name] += 1
        # Increment lifetime score in the database
        players_db[winner_name] += 1
    
    game_state['rounds_played'] += 1
    
    round_result = {
        'round': game_state['rounds_played'],
        f'{p1}_choice': choice_a,
        f'{p2}_choice': choice_b,
        'winner': winner_name,
        'timestamp': datetime.now().isoformat()
    }
    game_state['round_history'].append(round_result)
    
    # Check for Game Completion
    if game_state['rounds_played'] >= MAX_ROUNDS:
        game_state['game_over'] = True
        s1, s2 = game_state['scores'][p1], game_state['scores'][p2]
        game_state['winner'] = p1 if s1 > s2 else (p2 if s2 > s1 else 'tie')
    
    return jsonify({'success': True, 'data': {'round_result': round_result, 'game_state': game_state}})
@app.route('/api/game/setup_next', methods=['POST'])
def setup_next():
    """
    Initializes a subsequent game.
    - If previous game had a winner: Retains winner as P1, requires new P2 name input.
    - If previous game was a tie: Retains BOTH P1 and P2 for a rematch.
    """
    global game_state, players_db

    previous_result = game_state.get('winner')
    previous_p1 = game_state.get('player_a')
    previous_p2 = game_state.get('player_b')

    if not previous_p1 or not previous_p2:
        return jsonify({"error": "No previous game found. Start an initial game via /api/game/start first."}), 400

    # --- Scenario 1: Previous game was a Tie (Automatic Rematch) ---
    if previous_result == 'tie':
        # Automatically re-match the same two players
        p1_name = previous_p1
        p2_name = previous_p2
        message = f"Rematch initialized due to a tie: {p1_name} vs {p2_name}"

    # --- Scenario 2: Previous game had a Winner (Winner Retention, New Opponent Input) ---
    else: 
        # previous_result is the winner's name
        data = request.get_json()
        p2_name_input = data.get('player_b_name', '').strip()

        if not p2_name_input:
            return jsonify({"error": "Player 2 name is required to continue the tournament."}), 400

        if p2_name_input == previous_result:
            return jsonify({"error": f"Player 2 cannot be the previous winner ({previous_result}). Choose a new opponent."}), 400
        
        # Ensure new opponent is registered
        if p2_name_input not in players_db:
            players_db[p2_name_input] = 0
            print(f"Note: Auto-registered new player {p2_name_input}")
        
        p1_name = previous_result
        p2_name = p2_name_input
        message = f"Next game initialized: {p1_name} (P1, Retained Winner) vs {p2_name} (P2, New Opponent)"

    # --- Setup the new game state using determined p1_name and p2_name ---
    reset_game_state()
    game_state['player_a'] = p1_name
    game_state['player_b'] = p2_name
    game_state['scores'] = {p1_name: 0, p2_name: 0}

    return jsonify({
        "message": message,
        "state": game_state
    }), 200

@app.route('/api/leaderboard', methods=['GET'])
def get_leaderboard():
    # Sort by lifetime score descending
    sorted_db = sorted(players_db.items(), key=lambda x: x[1], reverse=True)
    leaderboard = [{"name": n, "score": s} for n, s in sorted_db]
    return jsonify({"leaderboard": leaderboard})

if __name__ == '__main__':
    app.run(debug=True, port=5000)