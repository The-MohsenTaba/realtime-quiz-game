import json
from channels.generic.websocket import AsyncWebsocketConsumer
from django.contrib.auth.models import User
from .models import GameSession, Question, Answer
from channels.db import database_sync_to_async
from django.utils import timezone


class GameConsumer(AsyncWebsocketConsumer):
    """WebSocket consumer for quiz game"""

    async def connect(self):
        self.game_id = self.scope['url_route']['kwargs']['game_id']
        self.game_group_name = f'game_{self.game_id}'

        # Join game group
        await self.channel_layer.group_add(
            self.game_group_name,
            self.channel_name
        )

        await self.accept()

        # Send initial game state
        await self.send_game_state()

    async def disconnect(self, close_code):
        # Leave game group
        await self.channel_layer.group_discard(
            self.game_group_name,
            self.channel_name
        )

    async def receive(self, text_data):
        """Handle incoming WebSocket messages"""
        try:
            data = json.loads(text_data)
            action = data.get('action')

            if action == 'join_game':
                await self.handle_join_game(data)
            elif action == 'submit_answer':
                await self.handle_submit_answer(data)
            elif action == 'start_game':
                await self.handle_start_game(data)

        except json.JSONDecodeError:
            await self.send_error("Invalid JSON format")

    async def handle_join_game(self, data):
        """Handle player joining the game"""
        player_username = data.get('player_username')
        if not player_username:
            await self.send_error("Player username required")
            return

        try:
            player = await self.get_user_by_username(player_username)
            game = await self.get_game_session(self.game_id)

            if not game:
                await self.send_error("Game not found")
                return

            # Add player to game if slot available
            if not game.player2 and game.player1 != player:
                game.player2 = player
                await database_sync_to_async(game.save)()

                # Notify all players in the game
                await self.channel_layer.group_send(
                    self.game_group_name,
                    {
                        'type': 'game_update',
                        'message': f'{player_username} joined the game'
                    }
                )

                await self.send_game_state()

        except User.DoesNotExist:
            await self.send_error("Player not found")

    async def handle_start_game(self, data):
        """Handle game start"""
        game = await self.get_game_session(self.game_id)
        if game and game.status == 'waiting' and game.player2:
            await database_sync_to_async(game.start_game)()

            await self.channel_layer.group_send(
                self.game_group_name,
                {
                    'type': 'game_started',
                    'message': 'Game has started!'
                }
            )

            await self.send_game_state()

    async def handle_submit_answer(self, data):
        """Handle answer submission"""
        player_username = data.get('player_username')
        answer_choice = data.get('answer')

        if not all([player_username, answer_choice]):
            await self.send_error("Player username and answer required")
            return

        try:
            player = await self.get_user_by_username(player_username)
            game = await self.get_game_session(self.game_id)

            if not game or game.status != 'in_progress':
                await self.send_error("Game not in progress")
                return

            current_question = await self.get_current_question(game)

            # Check if player already answered this question
            existing_answer = await self.get_existing_answer(game, player, current_question)
            if existing_answer:
                await self.send_error("Already answered this question")
                return

            # Create answer
            is_correct = current_question.is_correct_choice(answer_choice)
            answer = await database_sync_to_async(Answer.objects.create)(
                game_session=game,
                player=player,
                question=current_question,
                chosen_answer=answer_choice,
                is_correct=is_correct,
                points_awarded=1 if is_correct else 0
            )

            # Award points if correct
            if is_correct:
                player_number = 1 if game.player1 == player else 2
                await database_sync_to_async(game.add_points)(player_number, 1)

                # Notify all players
                await self.channel_layer.group_send(
                    self.game_group_name,
                    {
                        'type': 'answer_correct',
                        'player': player_username,
                        'question': current_question.order,
                        'message': f'{player_username} got it right!'
                    }
                )

                # Move to next question or finish game
                await self.advance_game(game)
            else:
                await self.send(text_data=json.dumps({
                    'type': 'answer_incorrect',
                    'message': 'Wrong answer!'
                }))

        except User.DoesNotExist:
            await self.send_error("Player not found")
        except Exception as e:
            await self.send_error(f"Error processing answer: {str(e)}")

    async def advance_game(self, game):
        """Move to next question or finish game"""
        questions_count = await self.get_questions_count()
        next_index = game.current_question_index + 1

        if next_index >= questions_count:
            # Game finished
            await database_sync_to_async(game.finish_game)()
            winner = await database_sync_to_async(game.get_winner)()

            await self.channel_layer.group_send(
                self.game_group_name,
                {
                    'type': 'game_finished',
                    'winner': winner.username if winner else None,
                    'player1_score': game.player1_score,
                    'player2_score': game.player2_score,
                    'message': f'Game finished! Winner: {winner.username if winner else "Tie"}'
                }
            )
        else:
            # Move to next question
            game.current_question_index = next_index
            await database_sync_to_async(game.save)()

            await self.channel_layer.group_send(
                self.game_group_name,
                {
                    'type': 'next_question',
                    'question_index': next_index,
                    'message': f'Moving to question {next_index + 1}'
                }
            )

        await self.send_game_state()

    async def send_game_state(self):
        """Send current game state to client"""
        try:
            # Get all data synchronously in one database operation
            game_data = await self._get_game_state_data()

            if not game_data:
                return

            await self.send(text_data=json.dumps(game_data))

        except Exception as e:
            await self.send_error(f"Error sending game state: {str(e)}")

    @database_sync_to_async
    def _get_game_state_data(self):
        """Get all game state data synchronously"""
        try:
            game = GameSession.objects.select_related('player1', 'player2').get(id=self.game_id)
        except GameSession.DoesNotExist:
            return None

        state = {
            'type': 'game_state',
            'game_id': game.id,
            'status': game.status,
            'player1': game.player1.username if game.player1 else None,
            'player2': game.player2.username if game.player2 else None,
            'player1_score': game.player1_score,
            'player2_score': game.player2_score,
            'current_question_index': game.current_question_index,
        }

        # Include current question if game in progress
        if game.status == 'in_progress':
            try:
                question = Question.objects.all()[game.current_question_index]
                state['current_question'] = {
                    'id': question.id,
                    'text': question.question_text,
                    'choices': [question.choice1, question.choice2, question.choice3]
                }
            except IndexError:
                pass  # No question available

        return state

    async def send_error(self, message):
        """Send error message to client"""
        await self.send(text_data=json.dumps({
            'type': 'error',
            'message': message
        }))

    # Database operations
    @database_sync_to_async
    def get_user_by_username(self, username):
        return User.objects.get(username=username)

    @database_sync_to_async
    def get_game_session(self, game_id):
        try:
            return GameSession.objects.select_related('player1', 'player2').get(id=game_id)
        except GameSession.DoesNotExist:
            return None

    @database_sync_to_async
    def get_current_question(self, game):
        try:
            return Question.objects.all()[game.current_question_index]
        except IndexError:
            return None

    @database_sync_to_async
    def get_existing_answer(self, game, player, question):
        return Answer.objects.filter(
            game_session=game,
            player=player,
            question=question
        ).first()

    @database_sync_to_async
    def get_questions_count(self):
        return Question.objects.count()

    # Channel layer event handlers
    async def game_update(self, event):
        """Handle game update events"""
        await self.send(text_data=json.dumps({
            'type': 'game_update',
            'message': event['message']
        }))

    async def game_started(self, event):
        """Handle game started events"""
        # Send the game started message
        await self.send(text_data=json.dumps({
            'type': 'game_started',
            'message': event['message']
        }))

        # Also send the updated game state with the first question
        await self.send_game_state()

    async def answer_correct(self, event):
        """Handle correct answer events"""
        await self.send(text_data=json.dumps({
            'type': event['type'],
            'player': event['player'],
            'question': event['question'],
            'message': event['message']
        }))

    async def next_question(self, event):
        """Handle next question events"""
        # Send the next question message
        await self.send(text_data=json.dumps({
            'type': 'next_question',
            'question_index': event['question_index'],
            'message': event['message']
        }))

        # Also send the updated game state with the new question
        await self.send_game_state()

    async def game_finished(self, event):
        """Handle game finished events"""
        await self.send(text_data=json.dumps({
            'type': 'game_finished',
            'winner': event['winner'],
            'player1_score': event['player1_score'],
            'player2_score': event['player2_score'],
            'message': event['message']
        }))