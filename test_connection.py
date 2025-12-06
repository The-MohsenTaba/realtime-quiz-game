#!/usr/bin/env python
"""
Test WebSocket connection to the running server
"""
import asyncio
import websockets
import json
import sys

async def test_connection():
    print("🧪 Testing WebSocket connection...")

    try:
        uri = "ws://127.0.0.1:8000/ws/game/1/"
        print(f"Connecting to: {uri}")

        async with websockets.connect(uri) as websocket:
            print("✅ Connected successfully!")

            # Test join game
            message = {"action": "join_game", "player_username": "test_player"}
            print(f"📤 Sending: {message}")

            await websocket.send(json.dumps(message))

            # Wait for response
            try:
                response = await asyncio.wait_for(websocket.recv(), timeout=5.0)
                print(f"📥 Received: {response}")
                print("✅ WebSocket test PASSED!")
                return True
            except asyncio.TimeoutError:
                print("❌ No response received (timeout)")
                return False

    except websockets.exceptions.ConnectionClosedError as e:
        print(f"❌ Connection closed: {e}")
        return False
    except Exception as e:
        print(f"❌ Connection failed: {e}")
        return False

if __name__ == "__main__":
    print("🎮 Django Quiz Game - WebSocket Test")
    print("=" * 40)

    try:
        success = asyncio.run(test_connection())
        if success:
            print("\n🎉 SUCCESS: Your realtime quiz app is working!")
            print("You can now test with multiple players!")
        else:
            print("\n❌ FAILED: Check that the server is running")
            print("Run: start_server.bat")
    except KeyboardInterrupt:
        print("\n👋 Test cancelled")
    except Exception as e:
        print(f"\n❌ Test error: {e}")
        print("\nMake sure:")
        print("1. Server is running (start_server.bat)")
        print("2. Port 8000 is not blocked")
        print("3. Game ID exists in database")