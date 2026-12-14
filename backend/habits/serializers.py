from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password
from rest_framework import serializers

from .models import Habit, HabitCompletion

User = get_user_model()


class HabitSerializer(serializers.ModelSerializer):
    today_completed = serializers.SerializerMethodField()
    today_completion_id = serializers.SerializerMethodField()

    class Meta:
        model = Habit
        fields = ["id", "title", "description", "category", "icon", "color", "created_at", "is_active", "today_completed", "today_completion_id"]
        read_only_fields = ["id", "created_at", "today_completed", "today_completion_id", "is_active"]

    def get_today_completed(self, habit):
        completion = self._today_completion(habit)
        return bool(completion and completion.completed)

    def get_today_completion_id(self, habit):
        completion = self._today_completion(habit)
        return completion.id if completion else None

    def _today_completion(self, habit):
        from django.utils import timezone
        completion_date = self.context.get("completion_date", timezone.localdate())
        return habit.completions.filter(completion_date=completion_date).first()


class HabitCompletionSerializer(serializers.ModelSerializer):
    class Meta:
        model = HabitCompletion
        fields = ["id", "habit", "completion_date", "completed", "created_at"]
        read_only_fields = ["id", "created_at"]

    def validate_habit(self, habit):
        if habit.user_id != self.context["request"].user.id:
            raise serializers.ValidationError("You can only record completions for your own habits.")
        return habit

    def validate(self, attrs):
        habit = attrs.get("habit", getattr(self.instance, "habit", None))
        completion_date = attrs.get("completion_date", getattr(self.instance, "completion_date", None))
        existing = HabitCompletion.objects.filter(habit=habit, completion_date=completion_date)
        if self.instance:
            existing = existing.exclude(pk=self.instance.pk)
        if existing.exists():
            raise serializers.ValidationError({"completion_date": "A completion record already exists for this habit and date."})
        return attrs


class RegistrationSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, min_length=8, style={"input_type": "password"})
    email = serializers.EmailField(required=True)

    class Meta:
        model = User
        fields = ["id", "username", "email", "password"]
        read_only_fields = ["id"]

    def validate_email(self, value):
        if User.objects.filter(email__iexact=value).exists():
            raise serializers.ValidationError("An account with this email already exists.")
        return value

    def validate(self, attrs):
        candidate = User(username=attrs.get("username", ""), email=attrs.get("email", ""))
        validate_password(attrs["password"], user=candidate)
        return attrs

    def create(self, validated_data):
        user = User.objects.create_user(**validated_data)
        from .defaults import create_default_habits
        create_default_habits(user)
        return user
