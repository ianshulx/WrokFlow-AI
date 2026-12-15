from django.contrib import admin
from .models import Workspace, Project

@admin.register(Workspace)
class WorkspaceAdmin(admin.ModelAdmin):
    list_display = ("name", "owner", "created_at")
    search_fields = ("name", "owner__email")

@admin.register(Project)
class ProjectAdmin(admin.ModelAdmin):
    list_display = ("title", "workspace", "created_at")
    list_filter = ("workspace",)
    search_fields = ("title",)