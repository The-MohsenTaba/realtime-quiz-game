from django.contrib import admin
from .models import Question, GameSession, Answer


@admin.register(Question)
class QuestionAdmin(admin.ModelAdmin):
    list_display = ['order', 'question_text', 'correct_choice']
    list_filter = ['correct_choice']
    search_fields = ['question_text', 'choice1', 'choice2', 'choice3']


@admin.register(GameSession)
class GameSessionAdmin(admin.ModelAdmin):
    list_display = ['id', 'player1', 'player2', 'status', 'player1_score', 'player2_score', 'created_at']
    list_filter = ['status', 'created_at']
    search_fields = ['player1__username', 'player2__username']


@admin.register(Answer)
class AnswerAdmin(admin.ModelAdmin):
    list_display = ['game_session', 'player', 'question', 'chosen_answer', 'is_correct', 'timestamp']
    list_filter = ['is_correct', 'timestamp']
    search_fields = ['player__username', 'question__question_text']