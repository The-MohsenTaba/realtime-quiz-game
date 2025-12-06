# Quiz Game - Django Realtime App

A realtime quiz game built with Django and WebSockets using Django Channels.

## Features

- **Realtime gameplay**: Built with WebSockets for instant communication
- **2-player competition**: Head-to-head quiz battles
- **11 questions per game**: Each with 3 multiple choice answers
- **Speed-based scoring**: First player to answer correctly gets the point
- **Live game state**: Real-time updates for both players

## Project Structure

```
quizgame/
├── quizgame/          # Django project settings
│   ├── settings.py    # Django settings with Channels config
│   ├── urls.py        # Main URL configuration
│   ├── asgi.py        # ASGI config for WebSockets
│   └── wsgi.py        # WSGI config
├── game/              # Quiz game app
│   ├── models.py      # Question, GameSession, Answer models
│   ├── consumers.py   # WebSocket consumer for realtime communication
│   ├── routing.py     # WebSocket URL routing
│   ├── admin.py       # Django admin configuration
│   └── management/commands/populate_questions.py  # Sample data
├── manage.py          # Django management script
└── requirements.txt   # Python dependencies
```

## Models

### Question
- `question_text`: The question text
- `choice1/2/3`: Three answer choices
- `correct_choice`: Which choice is correct (1, 2, or 3)
- `order`: Question order in the game

### GameSession
- `player1/player2`: The two competing players
- `status`: Game state (waiting/in_progress/finished)
- `current_question_index`: Current question being asked
- `player1_score/player2_score`: Current scores
- `created_at/started_at/finished_at`: Timestamps

### Answer
- `game_session`: Which game this answer belongs to
- `player`: Who answered
- `question`: Which question was answered
- `chosen_answer`: Which choice they picked (1, 2, or 3)
- `is_correct`: Whether the answer was correct
- `points_awarded`: Points earned (1 for correct, 0 for incorrect)

## Setup Instructions

1. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

2. **Run migrations:**
   ```bash
   python manage.py migrate
   ```

3. **Populate sample questions:**
   ```bash
   python manage.py populate_questions
   ```

4. **Start Redis server** (required for Channels):
   ```bash
   # Install Redis first, then:
   redis-server
   ```

5. **Run the development server:**
   ```bash
   python manage.py runserver
   ```

6. **Access Django admin** to create users and manage games:
   - Go to `http://127.0.0.1:8000/admin/`
   - Create user accounts for players

## WebSocket Communication

The game uses WebSocket connections at `ws://127.0.0.1:8000/ws/game/{game_id}/`

### Client Messages

- `join_game`: Join a game session
  ```json
  {
    "action": "join_game",
    "player_username": "player1"
  }
  ```

- `start_game`: Start the game (when both players are ready)
  ```json
  {
    "action": "start_game"
  }
  ```

- `submit_answer`: Submit an answer to a question
  ```json
  {
    "action": "submit_answer",
    "player_username": "player1",
    "answer": 2
  }
  ```

### Server Messages

- `game_state`: Current game state
- `game_update`: Player joined, etc.
- `game_started`: Game has begun
- `answer_correct`: A player got the answer right
- `next_question`: Moving to next question
- `game_finished`: Game completed with winner

## Next Steps

This is the foundation for the realtime quiz game. Next steps could include:

1. **Frontend**: Create HTML/JavaScript client for the game
2. **API endpoints**: REST API for game management
3. **User authentication**: Login system for players
4. **Game lobby**: Room where players can find and join games
5. **Timer system**: Time limits for answering questions
6. **Better UI**: Modern, responsive interface
7. **Statistics**: Track player performance over time

## Technologies Used

- **Django**: Web framework
- **Django Channels**: WebSocket support
- **Channels Redis**: Redis backend for Channels
- **SQLite**: Database (can be changed to PostgreSQL for production)