from rest_framework import serializers
from .models import Workspace, Project


class WorkspaceSerializer(serializers.ModelSerializer):
    owner_email = serializers.ReadOnlyField(source="owner.email")

    class Meta:
        model = Workspace
        fields = ["id", "name", "owner", "owner_email", "members", "created_at"]
        read_only_fields = ["owner", "created_at"]


class ProjectSerializer(serializers.ModelSerializer):
    workspace_name = serializers.ReadOnlyField(source="workspace.name")

    class Meta:
        model = Project
        fields = ["id", "workspace", "workspace_name", "title", "description", "created_at"]
        read_only_fields = ["created_at"]