from django.core.management.base import BaseCommand
from game.models import Question


class Command(BaseCommand):
    help = 'Populate database with sample quiz questions'

    def handle(self, *args, **options):
        # Quiz Game Mock Questions - 11 carefully crafted questions
        questions_data = [
            {
                'question_text': 'Which programming language is primarily used for web development and data science?',
                'choice1': 'Java',
                'choice2': 'Python',
                'choice3': 'C++',
                'correct_choice': 2,
                'order': 1
            },
            {
                'question_text': 'What does "HTTP" stand for in web addresses?',
                'choice1': 'HyperText Transfer Protocol',
                'choice2': 'High Tech Transfer Process',
                'choice3': 'Home Transfer Text Protocol',
                'correct_choice': 1,
                'order': 2
            },
            {
                'question_text': 'Which company developed the Android operating system?',
                'choice1': 'Apple',
                'choice2': 'Microsoft',
                'choice3': 'Google',
                'correct_choice': 3,
                'order': 3
            },
            {
                'question_text': 'What is the largest planet in our solar system?',
                'choice1': 'Saturn',
                'choice2': 'Jupiter',
                'choice3': 'Neptune',
                'correct_choice': 2,
                'order': 4
            },
            {
                'question_text': 'Which social media platform was founded by Mark Zuckerberg?',
                'choice1': 'Twitter',
                'choice2': 'Instagram',
                'choice3': 'Facebook',
                'correct_choice': 3,
                'order': 5
            },
            {
                'question_text': 'What does "AI" commonly stand for in technology?',
                'choice1': 'Automated Intelligence',
                'choice2': 'Artificial Intelligence',
                'choice3': 'Advanced Integration',
                'correct_choice': 2,
                'order': 6
            },
            {
                'question_text': 'Which cryptocurrency is often called "digital gold"?',
                'choice1': 'Ethereum',
                'choice2': 'Bitcoin',
                'choice3': 'Dogecoin',
                'correct_choice': 2,
                'order': 7
            },
            {
                'question_text': 'What year was the first iPhone released?',
                'choice1': '2005',
                'choice2': '2007',
                'choice3': '2009',
                'correct_choice': 2,
                'order': 8
            },
            {
                'question_text': 'Which cloud computing service is provided by Amazon?',
                'choice1': 'Azure',
                'choice2': 'Google Cloud',
                'choice3': 'AWS',
                'correct_choice': 3,
                'order': 9
            },
            {
                'question_text': 'What does "CSS" stand for in web development?',
                'choice1': 'Computer Style Sheets',
                'choice2': 'Cascading Style Sheets',
                'choice3': 'Creative Style System',
                'correct_choice': 2,
                'order': 10
            },
            {
                'question_text': 'Which company owns GitHub?',
                'choice1': 'Google',
                'choice2': 'Microsoft',
                'choice3': 'Apple',
                'correct_choice': 2,
                'order': 11
            },
        ]

        # Clear existing questions
        Question.objects.all().delete()

        # Create new questions
        for question_data in questions_data:
            Question.objects.create(**question_data)

        self.stdout.write(
            self.style.SUCCESS(f'Successfully populated {len(questions_data)} questions')
        )