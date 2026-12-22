
import uuid

from django.conf import settings
from django.db import models


class DynamicForm(models.Model):

    STATUS_CHOICES = [
        ('draft', 'Draft'),
        ('published', 'Published'),
        ('closed', 'Closed'),
    ]

    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='dynamic_forms'
    )

    title = models.CharField(max_length=255)

    description = models.TextField(
        blank=True,
        null=True
    )

    public_id = models.UUIDField(
        default=uuid.uuid4,
        unique=True,
        editable=False
    )

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='draft'
    )

    fields = models.JSONField(default=list)


    created_at = models.DateTimeField(auto_now_add=True)

    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.title

    @property
    def submission_count(self):
        return self.submissions.count()


class FormSubmission(models.Model):

    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('approved', 'Approved'),
        ('rejected', 'Rejected'),
    ]

    form = models.ForeignKey(
        DynamicForm,
        on_delete=models.CASCADE,
        related_name='submissions'
    )

    respondent_name = models.CharField(
        max_length=255,
        blank=True
    )

    respondent_email = models.EmailField(
        blank=True
    )

    response_data = models.JSONField(default=dict)
    is_test = models.BooleanField(default=False)

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='pending'
    )

    submitted_at = models.DateTimeField(
        auto_now_add=True
    )

    def __str__(self):
        return f'{self.form.title} - {self.id}'

    class Meta:
        ordering = ['-submitted_at']
