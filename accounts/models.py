from django.db import models
from django.contrib.auth.models import User


class Profile(models.Model):
    ROLE_CONTRIBUTOR = 'contributor'
    ROLE_REVIEWER = 'reviewer'
    ROLE_ADMIN = 'admin'

    ROLE_CHOICES = [
        (ROLE_CONTRIBUTOR, 'Contributeur'),
        (ROLE_REVIEWER, 'Reviewer'),
        (ROLE_ADMIN, 'Administrateur'),
    ]

    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default=ROLE_CONTRIBUTOR)

    def __str__(self):
        return f"{self.user.username} ({self.get_role_display()})"


class Notification(models.Model):
    TYPE_IDEA_CREATED = 'idea_created'
    TYPE_STATUS_CHANGED = 'status_changed'
    TYPE_COMMENT_ADDED = 'comment_added'
    TYPE_ASSIGNED = 'assigned'

    TYPE_CHOICES = [
        (TYPE_IDEA_CREATED, 'Nouvelle idée'),
        (TYPE_STATUS_CHANGED, 'Changement de statut'),
        (TYPE_COMMENT_ADDED, 'Nouveau commentaire'),
        (TYPE_ASSIGNED, 'Assignation'),
    ]

    recipient = models.ForeignKey(User, on_delete=models.CASCADE, related_name='notifications')
    type = models.CharField(max_length=20, choices=TYPE_CHOICES)
    title = models.CharField(max_length=200)
    message = models.TextField()
    link = models.CharField(max_length=200, blank=True)
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.title} - {self.recipient.username}"
