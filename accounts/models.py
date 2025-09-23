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

# Create your models here.
