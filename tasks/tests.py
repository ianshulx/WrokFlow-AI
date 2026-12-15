from django.test import TestCase

# Create your tests here.
import pytest
from django.contrib.auth import get_user_model
from rest_framework.test import APIClient
from workspaces.models import Workspace, Project
from tasks.models import Task

User = get_user_model()


@pytest.fixture
def api_client():
    return APIClient()


@pytest.fixture
def setup_multi_tenant_data(db):
    # Company A (Anshul)
    user_a = User.objects.create_user(email="anshul@test.com", username="anshul", password="Password123!")
    ws_a = Workspace.objects.create(name="Company A", owner=user_a)
    ws_a.members.add(user_a)
    proj_a = Project.objects.create(workspace=ws_a, title="Project Alpha")
    task_a = Task.objects.create(project=proj_a, title="Task A1", status=Task.Status.TODO)

    # Company B (Stranger)
    user_b = User.objects.create_user(email="stranger@test.com", username="stranger", password="Password123!")
    ws_b = Workspace.objects.create(name="Company B", owner=user_b)
    ws_b.members.add(user_b)
    proj_b = Project.objects.create(workspace=ws_b, title="Project Beta")
    task_b = Task.objects.create(project=proj_b, title="Task B1", status=Task.Status.TODO)

    return {"user_a": user_a, "task_a": task_a, "user_b": user_b, "task_b": task_b}


def test_unauthenticated_user_blocked(api_client, db):
    """Test 1: Bina JWT/login ke API 401/403 block karni chahiye"""
    response = api_client.get("/api/tasks/")
    assert response.status_code in [401, 403]


def test_multi_tenant_isolation(api_client, setup_multi_tenant_data):
    """Test 2: User A ko sirf Company A ka task dikhna chahiye, Company B ka nahi"""
    user_a = setup_multi_tenant_data["user_a"]
    api_client.force_authenticate(user=user_a)

    response = api_client.get("/api/tasks/")
    assert response.status_code == 200
    titles = [item["title"] for item in response.data["results"]]
    assert "Task A1" in titles
    assert "Task B1" not in titles


def test_mark_done_custom_action(api_client, setup_multi_tenant_data):
    """Test 3: POST /api/tasks/<id>/mark-done/ se status DONE hona chahiye"""
    user_a = setup_multi_tenant_data["user_a"]
    task_a = setup_multi_tenant_data["task_a"]
    api_client.force_authenticate(user=user_a)

    response = api_client.post(f"/api/tasks/{task_a.id}/mark-done/")
    assert response.status_code == 200
    task_a.refresh_from_db()
    assert task_a.status == Task.Status.DONE