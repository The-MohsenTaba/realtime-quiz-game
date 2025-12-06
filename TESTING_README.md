# 🧪 Testing Your Realtime Quiz App

## 🎯 Quick Start

### 1. Start the Server
Double-click: **`start_server.bat`**

You should see:
```
🎮 Django Quiz Game Server
🔧 Setting Django settings...
✓ DJANGO_SETTINGS_MODULE=quizgame.settings
🔍 Checking installations...
Python 3.11.x
✓ Daphne found
🚀 Starting Daphne ASGI server on port 8000...
📡 WebSocket URL: ws://127.0.0.1:8000/ws/game/[game_id]/
Starting server at tcp:port=8000:interface=127.0.0.1
```

### 2. Quick Test
Double-click: **`quick_test.bat`**

This will test if WebSocket connections work.

### 2. Test WebSocket Connection
Run: `python test_connection.py`

Expected output:
```
✅ Connected successfully!
📤 Sending: {"action": "join_game", "player_username": "test_player"}
📥 Received: {...game state...}
✅ WebSocket test PASSED!
```

## 🎮 Full Testing with Two Players

### Terminal 1: Start Server
```bash
start_server.bat
```

### Terminal 2: Player 1
```bash
wscat -c ws://127.0.0.1:8000/ws/game/1/
# Then send:
{"action": "join_game", "player_username": "player1"}
```

### Terminal 3: Player 2
```bash
wscat -c ws://127.0.0.1:8000/ws/game/1/
# Then send:
{"action": "join_game", "player_username": "player2"}
{"action": "start_game"}
```

### Test Flow:
1. **Player 1 joins** → Receives game state
2. **Player 2 joins** → Both see join messages
3. **Start game** → Both receive first question
4. **Answer questions** → See who answers first
5. **Auto-advance** → Next question appears
6. **Finish game** → Winner announced

## 📋 WebSocket Message Examples

```json
// Join game
{"action": "join_game", "player_username": "player1"}

// Start game (any player)
{"action": "start_game"}

// Answer question (1, 2, or 3)
{"action": "submit_answer", "player_username": "player1", "answer": 2}
```

## 🔧 Troubleshooting

### Server Won't Start
- Check Python and Daphne installation
- Verify `DJANGO_SETTINGS_MODULE` is set
- Try: `python run_daphne.py`

### WebSocket Connection Fails
- Confirm server is running on port 8000
- Check game ID exists in admin panel
- Try: `python test_connection.py`

### No Questions Showing
- Run: `python manage.py populate_questions`
- Check admin panel: `/admin/game/question/`

### Port Already in Use
- Change port: `daphne -p 8001 quizgame.asgi:application`
- Update WebSocket URLs accordingly

## 🎉 Success Indicators

- ✅ Server shows: "Starting server at tcp:port=8000"
- ✅ wscat connects without 404 error
- ✅ JSON messages receive responses
- ✅ Both terminals see each other's actions
- ✅ Questions advance automatically
- ✅ Winner announced after 11 questions

Your realtime quiz app is ready for testing! 🚀