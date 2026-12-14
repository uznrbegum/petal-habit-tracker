from datetime import date

from django.contrib.auth import get_user_model
from django.contrib.staticfiles import finders
from django.test import TestCase
from rest_framework.test import APIClient

from .defaults import create_default_habits
from .models import Habit, HabitCompletion

User = get_user_model()


class PetalApiTests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.user = User.objects.create_user(username="petal-user", email="petal@example.com", password="safe-password-123")
        create_default_habits(self.user)
        self.client.force_authenticate(self.user)

    def test_default_habits_are_idempotent(self):
        create_default_habits(self.user)
        self.assertEqual(Habit.objects.filter(user=self.user).count(), 6)

    def test_dashboard_counts_daily_and_weekly_records(self):
        habit = Habit.objects.filter(user=self.user).first()
        HabitCompletion.objects.create(habit=habit, completion_date=date(2026, 12, 14), completed=True)
        response = self.client.get("/api/dashboard/?date=2026-12-14")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["completed_habits"], 1)
        self.assertEqual(response.data["daily_completion_percentage"], 17)
        self.assertEqual(len(response.data["weekly_progress"]), 7)
        self.assertEqual(sum(day["completed"] for day in response.data["weekly_progress"]), 1)

    def test_user_cannot_read_or_edit_another_users_habits(self):
        other = User.objects.create_user(username="other", password="safe-password-123")
        other_habit = Habit.objects.create(user=other, title="Private")
        self.assertEqual(self.client.get(f"/api/habits/{other_habit.id}/").status_code, 404)
        self.assertEqual(self.client.patch(f"/api/habits/{other_habit.id}/", {"title": "Changed"}).status_code, 404)

    def test_completion_cannot_be_created_for_another_users_habit(self):
        other = User.objects.create_user(username="other", password="safe-password-123")
        other_habit = Habit.objects.create(user=other, title="Private")
        response = self.client.post("/api/completions/", {"habit": other_habit.id, "completion_date": "2026-12-14", "completed": True})
        self.assertEqual(response.status_code, 400)

    def test_duplicate_completion_for_same_date_is_rejected(self):
        habit = Habit.objects.filter(user=self.user).first()
        payload = {"habit": habit.id, "completion_date": "2026-12-14", "completed": True}
        self.assertEqual(self.client.post("/api/completions/", payload).status_code, 201)
        self.assertEqual(self.client.post("/api/completions/", payload).status_code, 400)

    def test_completion_can_be_updated_and_removed(self):
        habit = Habit.objects.filter(user=self.user).first()
        created = self.client.post("/api/completions/", {
            "habit": habit.id, "completion_date": "2026-12-14", "completed": False,
        })
        self.assertEqual(created.status_code, 201)
        completion_id = created.data["id"]
        updated = self.client.patch(f"/api/completions/{completion_id}/", {"completed": True})
        self.assertEqual(updated.status_code, 200)
        self.assertTrue(updated.data["completed"])
        self.assertEqual(self.client.delete(f"/api/completions/{completion_id}/").status_code, 204)

    def test_habit_create_edit_and_delete(self):
        response = self.client.post("/api/habits/", {"title": "Stretch", "description": "A small pause"})
        self.assertEqual(response.status_code, 201)
        habit_id = response.data["id"]
        self.assertTrue(Habit.objects.filter(id=habit_id, user=self.user, is_active=True).exists(), response.data)
        update_response = self.client.patch(f"/api/habits/{habit_id}/", {"title": "Stretch gently"})
        self.assertEqual(update_response.status_code, 200, getattr(update_response, "data", None))
        self.assertEqual(self.client.delete(f"/api/habits/{habit_id}/").status_code, 204)

    def test_private_api_requires_authentication(self):
        self.client.force_authenticate(user=None)
        self.assertEqual(self.client.get("/api/habits/").status_code, 401)

    def test_registration_returns_tokens_and_default_habits(self):
        self.client.force_authenticate(user=None)
        response = self.client.post("/api/auth/register/", {
            "username": "new-user", "email": "new@example.com", "password": "correct-horse-733",
        })
        self.assertEqual(response.status_code, 201)
        self.assertIn("access", response.data)
        self.assertIn("refresh", response.data)
        self.assertEqual(Habit.objects.filter(user__username="new-user").count(), 6)

    def test_jwt_login_and_refresh(self):
        self.client.force_authenticate(user=None)
        login = self.client.post("/api/auth/token/", {"username": "petal-user", "password": "safe-password-123"})
        self.assertEqual(login.status_code, 200)
        self.assertIn("access", login.data)
        refreshed = self.client.post("/api/auth/token/refresh/", {"refresh": login.data["refresh"]})
        self.assertEqual(refreshed.status_code, 200)
        self.assertIn("access", refreshed.data)

    def test_frontend_pages_are_served_by_django(self):
        self.assertEqual(self.client.get("/").status_code, 200)
        self.assertEqual(self.client.get("/login.html").status_code, 200)
        self.assertEqual(self.client.get("/register.html").status_code, 200)
        self.assertIsNotNone(finders.find("js/dashboard.js"))
        self.assertIsNotNone(finders.find("js/api.js"))
        self.assertIsNotNone(finders.find("assets/lily.svg"))
