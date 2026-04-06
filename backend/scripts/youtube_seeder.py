import os
import django
from decimal import Decimal
from datetime import timedelta
from django.utils import timezone

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
django.setup()

from django.contrib.auth import get_user_model
from apps.projects.models import Project
from apps.tasks.models import Task, Label, Sprint
from apps.comments.models import Comment
from apps.accounts.models import UserProfile

User = get_user_model()

def run_seeder():
    print("Clearing the database...")
    Task.objects.all().delete()
    Sprint.objects.all().delete()
    Label.objects.all().delete()
    Project.objects.all().delete()
    User.objects.exclude(username="admin").delete()

    print("Creating Team Members...")
    password = "TaskFlow@2026"
    
    # 5 Team Members
    pm = User.objects.create_user(username="sarah_pm", email="sarah@stream.tv", password=password, first_name="Sarah", last_name="Product")
    pm.profile.role = UserProfile.Role.ADMIN
    pm.profile.save()

    lead_dev = User.objects.create_user(username="david_lead", email="david@stream.tv", password=password, first_name="David", last_name="LeadDev")
    frontend = User.objects.create_user(username="mia_front", email="mia@stream.tv", password=password, first_name="Mia", last_name="Frontend")
    backend = User.objects.create_user(username="chen_back", email="chen@stream.tv", password=password, first_name="Chen", last_name="Backend")
    devops = User.objects.create_user(username="oliver_ops", email="oliver@stream.tv", password=password, first_name="Oliver", last_name="DevOps")

    print("Creating YouTube Clone Project...")
    project = Project.objects.create(name="StreamTV Core Platform", key="STV", owner=pm, description="Next-Gen Video Streaming Platform (YouTube Clone)")

    # Labels
    front_label = Label.objects.create(project=project, name="Frontend", color="#0284c7")
    back_label = Label.objects.create(project=project, name="Backend", color="#16a34a")
    infra_label = Label.objects.create(project=project, name="Infrastructure", color="#dc2626")
    ux_label = Label.objects.create(project=project, name="UX/UI", color="#9333ea")
    bug_label = Label.objects.create(project=project, name="Bug", color="#ef4444")

    # Sprints
    sprint1 = Sprint.objects.create(
        project=project, name="Sprint 1 - MVP Streaming", 
        start_date=timezone.localdate() - timedelta(days=5), 
        end_date=timezone.localdate() + timedelta(days=9), 
        status=Sprint.Status.ACTIVE
    )
    sprint2 = Sprint.objects.create(
        project=project, name="Sprint 2 - Monetization", 
        start_date=timezone.localdate() + timedelta(days=10), 
        end_date=timezone.localdate() + timedelta(days=24), 
        status=Sprint.Status.PLANNED
    )

    print("Creating Tasks...")
    # Infrastructure Task
    t1 = Task.objects.create(
        project=project, title="Set up AWS S3 and CloudFront for Video HLS Streaming",
        description="We need optimized CDNs to deliver 4K chunked video worldwide.",
        status=Task.Status.IN_PROGRESS, priority=Task.Priority.CRITICAL,
        assignee=devops, reporter=lead_dev, sprint=sprint1,
        estimated_hours=Decimal('20.0'), logged_hours=Decimal('12.5'), due_date=timezone.localdate() + timedelta(days=2)
    )
    t1.labels.add(infra_label)

    # Backend Task
    t2 = Task.objects.create(
        project=project, title="Build Video Transcoding Microservice",
        description="Use FFmpeg to convert raw mp4 uploads into 360p, 720p, and 1080p HLS segments.",
        status=Task.Status.OPEN, priority=Task.Priority.HIGH,
        assignee=backend, reporter=pm, sprint=sprint1,
        estimated_hours=Decimal('15.0'), logged_hours=Decimal('0.0'), due_date=timezone.localdate() + timedelta(days=5)
    )
    t2.labels.add(back_label)

    # Frontend Task
    t3 = Task.objects.create(
        project=project, title="Implement Custom HTML5 Video Player",
        description="Need a sleek player with quality toggle (Auto, 1080p, 720p), playback speed, and theater mode.",
        status=Task.Status.IN_PROGRESS, priority=Task.Priority.HIGH,
        assignee=frontend, reporter=pm, sprint=sprint1,
        estimated_hours=Decimal('18.0'), logged_hours=Decimal('8.0'), due_date=timezone.localdate() + timedelta(days=4)
    )
    t3.labels.add(front_label, ux_label)
    
    # Blocked Task
    t4 = Task.objects.create(
        project=project, title="Ad Insertion Engine (Pre-roll)",
        description="Insert 5-second skipped ads before playback. Currently blocked by legal approvals.",
        status=Task.Status.BLOCKED, priority=Task.Priority.MEDIUM,
        assignee=backend, reporter=pm, sprint=sprint2,
        estimated_hours=Decimal('12.0')
    )
    t4.labels.add(back_label)

    # Resolved Task
    t5 = Task.objects.create(
        project=project, title="Design Database Schema for Comments and Likes",
        description="Mapping out relationships for user engagement metrics.",
        status=Task.Status.RESOLVED, priority=Task.Priority.HIGH,
        assignee=lead_dev, reporter=pm, sprint=sprint1,
        estimated_hours=Decimal('5.0'), logged_hours=Decimal('5.0')
    )
    t5.labels.add(back_label)

    # Comments
    Comment.objects.create(task=t3, author=lead_dev, content="Make sure to test it heavily on Safari. HLS behaves weirdly there.")
    Comment.objects.create(task=t3, author=frontend, content="Good call, I'll add an explicit HLS.js fallback.")
    Comment.objects.create(task=t4, author=pm, content="Legal just sent the ad specs. I will unblock this task tomorrow.")

    print("Success! YouTube Clone seed data generated.")

if __name__ == '__main__':
    run_seeder()
