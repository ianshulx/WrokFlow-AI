import time
from celery import shared_task


@shared_task
def send_task_assigned_notification(task_title: str, user_email: str):
    time.sleep(2)  # Simulate email/Slack API delay
    print(f"[CELERY WORKER] Notification sent to {user_email} for task: '{task_title}'")
    return f"Sent to {user_email}"

