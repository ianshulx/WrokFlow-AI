from django.contrib.auth import get_user_model
from django.db.models import Q
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from .models import Workspace, Project
from .serializers import WorkspaceSerializer, ProjectSerializer
from .permissions import IsWorkspaceOwnerOrReadOnly

User = get_user_model()


class WorkspaceViewSet(viewsets.ModelViewSet):
    serializer_class = WorkspaceSerializer
    permission_classes = [IsAuthenticated, IsWorkspaceOwnerOrReadOnly]

    def get_queryset(self):
        user = self.request.user
        return Workspace.objects.filter(Q(owner=user) | Q(members=user)).distinct()

    def perform_create(self, serializer):
        workspace = serializer.save(owner=self.request.user)
        workspace.members.add(self.request.user)

    # Custom Endpoint: POST /api/workspaces/<id>/add-member/
    @action(detail=True, methods=["post"], url_path="add-member")
    def add_member(self, request, pk=None):
        workspace = self.get_object()
        email = request.data.get("email")

        if not email:
            return Response({"error": "Email required hai."}, status=status.HTTP_400_BAD_REQUEST)

        try:
            user_to_add = User.objects.get(email=email)
        except User.DoesNotExist:
            return Response({"error": "Is email se koi user nahi mila."}, status=status.HTTP_404_NOT_FOUND)

        workspace.members.add(user_to_add)
        return Response({"message": f"{email} ko '{workspace.name}' mein add kar diya gaya!"})


class ProjectViewSet(viewsets.ModelViewSet):
    serializer_class = ProjectSerializer

    def get_queryset(self):
        user = self.request.user
        return Project.objects.select_related("workspace").filter(
            Q(workspace__owner=user) | Q(workspace__members=user)
        ).distinct()