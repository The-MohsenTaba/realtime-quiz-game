from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone


class Question(models.Model):
    """Model for quiz questions with 3 choices"""
    question_text = models.TextField()
    choice1 = models.CharField(max_length=200)
    choice2 = models.CharField(max_length=200)
    choice3 = models.CharField(max_length=200)
    correct_choice = models.IntegerField(
        choices=[(1, 'Choice 1'), (2, 'Choice 2'), (3, 'Choice 3')],
        help_text="The number of the correct choice (1, 2, or 3)"
    )
    order = models.IntegerField(default=0, help_text="Order of question in the game")

    class Meta:
        ordering = ['order']

    def __str__(self):
        return f"Question {self.order}: {self.question_text[:50]}..."

    def is_correct_choice(self, choice_number):
        """Check if the given choice number is correct"""
        return self.correct_choice == choice_number


class GameSession(models.Model):
    """Model for a quiz game session between two players"""

    STATUS_CHOICES = [
        ('waiting', 'Waiting for players'),
        ('in_progress', 'Game in progress'),
        ('finished', 'Game finished'),
    ]

    player1 = models.ForeignKey(User, related_name='games_as_player1', on_delete=models.CASCADE)
    player2 = models.ForeignKey(User, related_name='games_as_player2', on_delete=models.CASCADE, null=True, blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='waiting')
    current_question_index = models.IntegerField(default=0)
    player1_score = models.IntegerField(default=0)
    player2_score = models.IntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    started_at = models.DateTimeField(null=True, blank=True)
    finished_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"Game {self.id}: {self.player1.username} vs {self.player2.username if self.player2 else 'Waiting'}"

    def start_game(self):
        """Start the game"""
        if self.status == 'waiting' and self.player2:
            self.status = 'in_progress'
            self.started_at = timezone.now()
            self.save()

    def finish_game(self):
        """Finish the game"""
        if self.status == 'in_progress':
            self.status = 'finished'
            self.finished_at = timezone.now()
            self.save()

    def get_winner(self):
        """Return the winner or None if tie"""
        if self.status != 'finished':
            return None

        if self.player1_score > self.player2_score:
            return self.player1
        elif self.player2_score > self.player1_score:
            return self.player2
        else:
            return None  # Tie

    def add_points(self, player_number, points=1):
        """Add points to a player"""
        if player_number == 1:
            self.player1_score += points
        elif player_number == 2:
            self.player2_score += points
        self.save()


class Answer(models.Model):
    """Model to track player answers during a game"""

    game_session = models.ForeignKey(GameSession, on_delete=models.CASCADE, related_name='answers')
    player = models.ForeignKey(User, on_delete=models.CASCADE)
    question = models.ForeignKey(Question, on_delete=models.CASCADE)
    chosen_answer = models.IntegerField(
        choices=[(1, 'Choice 1'), (2, 'Choice 2'), (3, 'Choice 3')]
    )
    timestamp = models.DateTimeField(auto_now_add=True)
    is_correct = models.BooleanField(default=False)
    points_awarded = models.IntegerField(default=0)

    class Meta:
        ordering = ['timestamp']
        unique_together = ['game_session', 'player', 'question']  # One answer per player per question per game

    def __str__(self):
        return f"{self.player.username} answered {self.chosen_answer} for Q{self.question.order}"

    def save(self, *args, **kwargs):
        # Automatically determine if answer is correct
        self.is_correct = self.question.is_correct_choice(self.chosen_answer)
        if self.is_correct:
            self.points_awarded = 1
        super().save(*args, **kwargs)