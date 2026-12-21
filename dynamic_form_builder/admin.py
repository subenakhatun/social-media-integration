from django.contrib import admin
from .models import DynamicForm, FormSubmission


@admin.register(DynamicForm)
class DynamicFormAdmin(admin.ModelAdmin):
    list_display = (
        'title',
        'created_by',
        'status',
        'submission_count',
        'created_at',
    )

    list_filter = ('status', 'created_at')

    search_fields = (
        'title',
        'created_by__username',
    )

    readonly_fields = (
        'public_id',
        'created_at',
        'updated_at',
    )


@admin.register(FormSubmission)
class FormSubmissionAdmin(admin.ModelAdmin):
    list_display = (
        'form',
        'respondent_name',
        'respondent_email',
        'status',
        'submitted_at',
    )

    list_filter = ('status', 'submitted_at')

    search_fields = (
        'respondent_name',
        'respondent_email',
        'form__title',
    )

    readonly_fields = ('submitted_at',)