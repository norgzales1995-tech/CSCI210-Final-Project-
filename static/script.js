/**
 * Rock-Paper-Scissors Game - Frontend JavaScript
 * Demonstrates RESTful API consumption
 */

// DOM Elements
const playBtn = document.getElementById('play-btn');
const resetBtn = document.getElementById('reset-btn');
const scoreAElement = document.getElementById('score-a');
const scoreBElement = document.getElementById('score-b');
const choiceAElement = document.getElementById('choice-a');
const choiceBElement = document.getElementById('choice-b');
const roundNumber = document.getElementById('round-number');
const messageBox = document.getElementById('message-box');
const historyContainer = document.getElementById('history-container');

// Emoji mapping for choices
const choiceEmojis = {
    'rock': '✊',
    'paper': '✋',
    'scissors': '✌️'
};

/**
 * Makes a RESTful API call
 * Demonstrates: HTTP methods, JSON handling, async/await
 * 
 * @param {string} url - The API endpoint
 * @param {string} method - HTTP method (GET, POST, etc.)
 * @param {object} data - Optional data to send
 */
async function apiCall(url, method = 'GET', data = null) {
    try {
        const options = {
            method: method,
            headers: {
                'Content-Type': 'application/json'
            }
        };

        // Add body for POST requests
        if (data && method === 'POST') {
            options.body = JSON.stringify(data);
        }

        console.log(`🌐 RESTful API Call: ${method} ${url}`);
        
        const response = await fetch(url, options);
        const result = await response.json();

        console.log(`📥 Response Status: ${response.status}`, result);

        return {
            success: response.ok,
            data: result,
            status: response.status
        };
    } catch (error) {
        console.error('❌ API Error:', error);
        return {
            success: false,
            error: error.message
        };
    }
}

/**
 * Update the UI with current game state
 */
function updateUI(gameState) {
    // Update scores
    scoreAElement.textContent = gameState.scores.PalomarA;
    scoreBElement.textContent = gameState.scores.PalomarB;
    
    // Update round number
    roundNumber.textContent = gameState.rounds_played;
    
    // Enable/disable play button based on game state
    playBtn.disabled = gameState.game_over;
    
    // Update history
    updateHistory(gameState.history);
}

/**
 * Display a message to the user
 */
function showMessage(message, type = '') {
    messageBox.textContent = message;
    messageBox.className = 'message-box ' + type;
}

/**
 * Update the history display
 */
function updateHistory(history) {
    historyContainer.innerHTML = '';
    
    // Display history in reverse order (most recent first)
    [...history].reverse().forEach(round => {
        const historyItem = document.createElement('div');
        historyItem.className = 'history-item';
        
        const winnerText = round.winner === 'tie' 
            ? 'Tie!' 
            : `${round.winner} wins!`;
        
        historyItem.innerHTML = `
            <strong>Round ${round.round}:</strong>
            PalomarA ${choiceEmojis[round.PalomarA_choice]} vs 
            PalomarB ${choiceEmojis[round.PalomarB_choice]} - 
            <strong>${winnerText}</strong>
        `;
        
        historyContainer.appendChild(historyItem);
    });
}

/**
 * Play a round of the game
 * Demonstrates: POST request to /api/game/play
 */
async function playRound() {
    // Disable button during play
    playBtn.disabled = true;
    showMessage('Playing round...', 'round-result');
    
    // Clear previous choices
    choiceAElement.textContent = '?';
    choiceBElement.textContent = '?';
    
    // Make RESTful POST request to play a round
    const response = await apiCall('/api/game/play', 'POST');
    
    if (response.success && response.data.success) {
        const roundResult = response.data.data.round_result;
        const gameState = response.data.data.game_state;
        
        // Animate the choices appearing
        setTimeout(() => {
            choiceAElement.textContent = choiceEmojis[roundResult.PalomarA_choice];
            choiceBElement.textContent = choiceEmojis[roundResult.PalomarB_choice];
            
            // Add animation class
            choiceAElement.classList.add('animate');
            choiceBElement.classList.add('animate');
            
            // Remove animation class after animation completes
            setTimeout(() => {
                choiceAElement.classList.remove('animate');
                choiceBElement.classList.remove('animate');
            }, 500);
        }, 300);
        
        // Display round result
        const winnerText = roundResult.winner === 'tie' 
            ? 'Round tied!' 
            : `${roundResult.winner} wins this round!`;
        
        showMessage(winnerText, 'round-result');
        
        // Update UI with new game state
        updateUI(gameState);
        
        // Check if game is over
        if (gameState.game_over) {
            setTimeout(() => announceWinner(gameState), 1000);
        }
    } else {
        showMessage(response.data.error || 'Error playing round', 'error');
        playBtn.disabled = false;
    }
}

/**
 * Announce the final winner
 */
function announceWinner(gameState) {
    let message = '';
    let messageType = '';
    
    if (gameState.winner === 'tie') {
        message = `🤝 Game Over! It's a TIE! (${gameState.scores.PalomarA} - ${gameState.scores.PalomarB})`;
        messageType = 'tie';
    } else {
        message = `🎉 Game Over! ${gameState.winner} WINS! (${gameState.scores.PalomarA} - ${gameState.scores.PalomarB})`;
        messageType = 'winner';
    }
    
    showMessage(message, messageType);
}

/**
 * Reset the game
 * Demonstrates: POST request to /api/game/reset
 */
async function resetGame() {
    showMessage('Resetting game...', '');
    
    // Make RESTful POST request to reset
    const response = await apiCall('/api/game/reset', 'POST');
    
    if (response.success && response.data.success) {
        // Clear UI
        choiceAElement.textContent = '?';
        choiceBElement.textContent = '?';
        
        // Update UI with reset state
        updateUI(response.data.data);
        
        showMessage('Game reset! Ready to play!', 'round-result');
        playBtn.disabled = false;
    } else {
        showMessage('Error resetting game', 'error');
    }
}

/**
 * Load initial game state
 * Demonstrates: GET request to /api/game
 */
async function loadGameState() {
    console.log('📊 Loading initial game state...');
    
    // Make RESTful GET request
    const response = await apiCall('/api/game', 'GET');
    
    if (response.success && response.data.success) {
        updateUI(response.data.data);
        
        if (response.data.data.game_over) {
            announceWinner(response.data.data);
        } else {
            showMessage('Ready to play! Click "Play Round" to start.', 'round-result');
        }
    } else {
        showMessage('Error loading game state', 'error');
    }
}

/**
 * Get game statistics (example of another GET endpoint)
 * Demonstrates: GET request to /api/game/stats
 */
async function getStats() {
    const response = await apiCall('/api/game/stats', 'GET');
    
    if (response.success) {
        console.log('📈 Game Statistics:', response.data.data);
    }
}

// Event Listeners
playBtn.addEventListener('click', playRound);
resetBtn.addEventListener('click', resetGame);

// Initialize the game when page loads
document.addEventListener('DOMContentLoaded', () => {
    console.log('🎮 Rock-Paper-Scissors Game Initialized');
    console.log('📚 This game demonstrates RESTful API principles:');
    console.log('   - GET requests for retrieving data');
    console.log('   - POST requests for actions');
    console.log('   - JSON data format');
    console.log('   - Stateless communication');
    
    loadGameState();
    
    // Example: Get stats (check console)
    getStats();
});
