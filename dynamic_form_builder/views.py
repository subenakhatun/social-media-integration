
from django.shortcuts import render
from django.contrib.auth.decorators import login_required

from .models import DynamicForm, FormSubmission


@login_required
def builder_dashboard(request):

    forms = (
        DynamicForm.objects
        .filter(created_by=request.user)
        .prefetch_related('submissions')
        .order_by('-updated_at')
    )

    submissions = (
        FormSubmission.objects
        .filter(form__created_by=request.user)
        .select_related('form')
        .order_by('-submitted_at')
    )

    forms_data = []

    for form in forms:
        forms_data.append({
            'id': form.id,
            'name': form.title,
            'status': form.status.capitalize(),
            'submissions': form.submission_count,
            'created': form.created_at.isoformat(),
            'updated': form.updated_at.isoformat(),
            'fieldData': form.fields,
        })

    submissions_data = []

    for submission in submissions:
        submissions_data.append({
            'id': submission.id,
            'name': submission.respondent_name,
            'email': submission.respondent_email,
            'form': submission.form.title,
            'date': submission.submitted_at.isoformat(),
            'status': submission.status.capitalize(),
            'response_data': submission.response_data,
        })

    context = {
        'forms': forms,
        'submissions': submissions,

        'forms_data': forms_data,
        'submissions_data': submissions_data,

        'total_forms': forms.count(),

        'published_forms': forms.filter(
            status='published'
        ).count(),

        'draft_forms': forms.filter(
            status='draft'
        ).count(),

        'total_submissions': submissions.count(),
    }

    return render(
        request,
        'dynamic_form_builder/builder.html',
        context
    )
