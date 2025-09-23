from django.db import models
from django.contrib.auth.models import User


class Idea(models.Model):
    STATUS_SUBMITTED = 'submitted'
    STATUS_REVIEW = 'in_review'
    STATUS_APPROVED = 'approved'
    STATUS_REJECTED = 'rejected'
    STATUS_CONTRACTED = 'contracted'

    STATUS_CHOICES = [
        (STATUS_SUBMITTED, 'Soumise'),
        (STATUS_REVIEW, 'En évaluation'),
        (STATUS_APPROVED, 'Validée'),
        (STATUS_REJECTED, 'Rejetée'),
        (STATUS_CONTRACTED, 'Contractualisée'),
    ]

    title = models.CharField(max_length=200)
    description = models.TextField()
    objectives = models.TextField(blank=True)
    domain = models.CharField(max_length=100, blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default=STATUS_SUBMITTED)
    created_by = models.ForeignKey(User, on_delete=models.CASCADE, related_name='ideas')
    reviewers = models.ManyToManyField(User, blank=True, related_name='ideas_to_review')
    assigned_reviewer = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='assigned_ideas')
    rating = models.PositiveSmallIntegerField(null=True, blank=True)
    archived = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self) -> str:
        return self.title


class IdeaAttachment(models.Model):
    idea = models.ForeignKey(Idea, on_delete=models.CASCADE, related_name='attachments')
    file = models.FileField(upload_to='attachments/%Y/%m/%d/')
    uploaded_at = models.DateTimeField(auto_now_add=True)


class IdeaComment(models.Model):
    idea = models.ForeignKey(Idea, on_delete=models.CASCADE, related_name='comments')
    author = models.ForeignKey(User, on_delete=models.CASCADE)
    content = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']


class IdeaStatusHistory(models.Model):
    idea = models.ForeignKey(Idea, on_delete=models.CASCADE, related_name='history')
    previous_status = models.CharField(max_length=20, blank=True)
    new_status = models.CharField(max_length=20)
    changed_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    changed_at = models.DateTimeField(auto_now_add=True)

# Create your models here.
