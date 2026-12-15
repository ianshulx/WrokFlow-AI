from django.db.models import Q
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from .models import Task
from .serializers import TaskSerializer
from django.utils.decorators import method_decorator
from django.views.decorators.cache import cache_page
from django.views.decorators.vary import vary_on_headers

# TaskViewSet ke andar yeh method add kijiye:
@method_decorator(cache_page(60))  # 60 seconds tak cache rahega
@method_decorator(vary_on_headers("Authorization"))  # Har user ka apna alag cache!
def list(self, request, *args, **kwargs):
        return super().list(request, *args, **kwargs)

class TaskViewSet(viewsets.ModelViewSet):
    serializer_class = TaskSerializer
    filterset_fields = ["status", "priority", "project", "assigned_to"]
    search_fields = ["title", "description"]
    ordering_fields = ["created_at", "due_date", "priority"]
    ordering = ["-created_at"]

    def get_queryset(self):
        user = self.request.user
        return Task.objects.select_related("project", "assigned_to").filter(
            Q(project__workspace__owner=user) | Q(project__workspace__members=user)
        ).distinct()

    # Custom Endpoint: POST /api/tasks/<id>/mark-done/
    @action(detail=True, methods=["post"], url_path="mark-done")
    def mark_done(self, request, pk=None):
        task = self.get_object()
        task.status = Task.Status.DONE
        task.save(update_fields=["status"])
        return Response(
            {"message": f"Task '{task.title}' DONE mark ho gaya!", "status": task.status},
            status=status.HTTP_200_OK,
        )