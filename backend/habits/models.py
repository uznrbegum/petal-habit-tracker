from django.conf import settings
from django.db import models


class Habit(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="habits")
    title = models.CharField(max_length=100)
    description = models.CharField(max_length=240, blank=True)
    category = models.CharField(max_length=50, blank=True, default="wellness")
    icon = models.CharField(max_length=32, blank=True, default="water")
    color = models.CharField(max_length=7, blank=True, default="#A3B381")
    created_at = models.DateTimeField(auto_now_add=True)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ["created_at", "id"]
        constraints = [models.UniqueConstraint(fields=["user", "title"], name="unique_habit_title_per_user")]

    def __str__(self):
        return self.title


class HabitCompletion(models.Model):
    habit = models.ForeignKey(Habit, on_delete=models.CASCADE, related_name="completions")
    completion_date = models.DateField()
    completed = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-completion_date", "id"]
        constraints = [models.UniqueConstraint(fields=["habit", "completion_date"], name="unique_habit_completion_per_day")]

    def __str__(self):
        return f"{self.habit.title} — {self.completion_date}"
