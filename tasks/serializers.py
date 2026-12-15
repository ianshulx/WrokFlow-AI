from rest_framework import serializers
from .models import Task


class TaskSerializer(serializers.ModelSerializer):
    project_title = serializers.ReadOnlyField(source="project.title")
    assigned_to_email = serializers.ReadOnlyField(source="assigned_to.email")

    class Meta:
        model = Task
        fields = [
            "id",
            "project",
            "project_title",
            "assigned_to",
            "assigned_to_email",
            "title",
            "description",
            "status",
            "priority",
            "due_date",
            "created_at",
        ]
        read_only_fields = ["created_at"]

    def validate_title(self, value):
        if len(value.strip()) < 3:
            raise serializers.ValidationError("Task title kam se kam 3 characters ka hona chahiye.")
        return value