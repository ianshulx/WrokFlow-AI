from django.db.models.signals import post_save
from django.dispatch import receiver
from .models import Task


@receiver(post_save, sender=Task)
def task_saved_handler(sender, instance, created, **kwargs):
    if created:
        print(f"[SIGNAL - NEW TASK] '{instance.title}' create hua (Project: {instance.project.title})")
    else:
        print(f"[SIGNAL - UPDATED] '{instance.title}' update hua -> Status: {instance.status}")