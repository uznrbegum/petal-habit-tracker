from datetime import timedelta

from django.contrib.auth import get_user_model
from django.db import IntegrityError, transaction
from django.utils import timezone
from rest_framework import permissions, status, viewsets
from rest_framework.decorators import api_view, permission_classes
from rest_framework.exceptions import ValidationError
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer
from rest_framework_simplejwt.tokens import RefreshToken

from .models import Habit, HabitCompletion
from .serializers import HabitCompletionSerializer, HabitSerializer, RegistrationSerializer

User = get_user_model()


class RegisterView(APIView):
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        serializer = RegistrationSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        with transaction.atomic():
            user = serializer.save()
            token = TokenObtainPairSerializer.get_token(user)
        return Response({"user": {"id": user.id, "username": user.username}, "refresh": str(token), "access": str(token.access_token)}, status=status.HTTP_201_CREATED)


class UserView(APIView):
    def get(self, request):
        return Response({"id": request.user.id, "username": request.user.username, "email": request.user.email})


class LogoutView(APIView):
    def post(self, request):
        try:
            RefreshToken(request.data.get("refresh", "")).blacklist()
        except Exception:
            raise ValidationError({"refresh": "A valid refresh token is required."})
        return Response(status=status.HTTP_205_RESET_CONTENT)


class HabitViewSet(viewsets.ModelViewSet):
    serializer_class = HabitSerializer

    def get_queryset(self):
        return Habit.objects.filter(user=self.request.user, is_active=True)

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)

    def perform_destroy(self, instance):
        instance.delete()


class CompletionViewSet(viewsets.ModelViewSet):
    serializer_class = HabitCompletionSerializer
    http_method_names = ["get", "post", "patch", "delete", "head", "options"]

    def get_queryset(self):
        return HabitCompletion.objects.filter(habit__user=self.request.user)

    def perform_create(self, serializer):
        try:
            serializer.save()
        except IntegrityError:
            raise ValidationError({"completion_date": "A completion record already exists for this habit and date."})


@api_view(["GET"])
def dashboard(request):
    selected_date = timezone.localdate()
    date_value = request.query_params.get("date")
    if date_value:
        try:
            from datetime import date
            selected_date = date.fromisoformat(date_value)
        except ValueError:
            raise ValidationError({"date": "Use an ISO date (YYYY-MM-DD)."})

    user_habits = Habit.objects.filter(user=request.user, is_active=True).prefetch_related("completions")
    habit_data = HabitSerializer(user_habits, many=True, context={"request": request, "completion_date": selected_date}).data
    total = len(habit_data)
    selected_completions = HabitCompletion.objects.filter(habit__user=request.user, habit__is_active=True, completion_date=selected_date, completed=True)
    completed_count = selected_completions.count()
    daily_percent = round(completed_count * 100 / total) if total else 0
    week_start = selected_date - timedelta(days=selected_date.weekday())
    week_end = week_start + timedelta(days=6)
    weekly = []
    weekly_total = 0
    weekly_done = 0
    for offset in range(7):
        day = week_start + timedelta(days=offset)
        completed = HabitCompletion.objects.filter(habit__user=request.user, habit__is_active=True, completion_date=day, completed=True).count()
        percent = round(completed * 100 / total) if total else 0
        weekly.append({
            "date": day.isoformat(), "label": day.strftime("%A"),
            "short_label": day.strftime("%a")[0], "completed": completed,
            "total": total, "percentage": percent,
        })
        weekly_done += completed
        weekly_total += total
    average = round(weekly_done * 100 / weekly_total) if weekly_total else 0
    return Response({
        "date": selected_date.isoformat(), "total_active_habits": total,
        "completed_habits": completed_count, "daily_completion_percentage": daily_percent,
        "habits": habit_data, "weekly_progress": weekly,
        "weekly_average_percentage": average, "weekly_completed": weekly_done,
        "week_range": f"{week_start.strftime('%b %-d')} – {week_end.strftime('%b %-d')}",
    })
