from .models import Habit

DEFAULT_HABITS = [
    ("Drink Water", "Give your body a little love", "wellness", "water"),
    ("Read 20 Minutes", "A few pages for a quieter mind", "learning", "read"),
    ("Morning Skincare", "Your gentle moment in the mirror", "self-care", "skin"),
    ("Exercise", "A little movement goes a long way", "movement", "move"),
    ("Journal", "Make space for what’s on your mind", "mindfulness", "journal"),
    ("Sleep Before 11 PM", "Tomorrow-you will thank you", "rest", "sleep"),
]


def create_default_habits(user):
    for title, description, category, icon in DEFAULT_HABITS:
        Habit.objects.get_or_create(user=user, title=title, defaults={
            "description": description, "category": category, "icon": icon,
        })
