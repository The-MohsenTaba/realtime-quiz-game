from django.core.management.base import BaseCommand
from game.models import Question


class Command(BaseCommand):
    help = 'Display all quiz questions in the database'

    def handle(self, *args, **options):
        questions = Question.objects.all().order_by('order')

        if not questions:
            self.stdout.write(
                self.style.WARNING('No questions found in database. Run "python manage.py populate_questions" first.')
            )
            return

        self.stdout.write(
            self.style.SUCCESS(f'Found {questions.count()} questions:\n')
        )

        for question in questions:
            self.stdout.write(f'Question {question.order}: {question.question_text}')
            self.stdout.write(f'  A) {question.choice1}')
            self.stdout.write(f'  B) {question.choice2}')
            self.stdout.write(f'  C) {question.choice3}')

            correct_answer = getattr(question, f'choice{question.correct_choice}')
            self.stdout.write(
                self.style.SUCCESS(f'  ✓ Correct Answer: {correct_answer} (Choice {question.correct_choice})')
            )
            self.stdout.write('')  # Empty line for spacing