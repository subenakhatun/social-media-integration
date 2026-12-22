
from django.shortcuts import render
from django.contrib.auth.decorators import login_required

from .models import DynamicForm, FormSubmission
import json

from django.http import JsonResponse
from django.views.decorators.http import require_POST
from django.views.decorators.csrf import ensure_csrf_cookie
from django.shortcuts import render, get_object_or_404

@ensure_csrf_cookie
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
            'public_id': str(form.public_id),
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
            'fields': submission.form.fields,
            'is_test': submission.is_test,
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

        'pending_submissions': submissions.filter(
            status='pending'
        ).count(),

        'approved_submissions': submissions.filter(
            status='approved'
        ).count(),

        'rejected_submissions': submissions.filter(
            status='rejected'
        ).count(),
    }


    return render(
        request,
        'dynamic_form_builder/builder.html',
        context
    )


@login_required
@require_POST
def save_form(request):

    try:
        data = json.loads(request.body)

        form_id = data.get('id')
        title = data.get('name', '').strip()
        fields = data.get('fields', [])
        status = data.get('status', 'draft')

        if not title:
            return JsonResponse({
                'success': False,
                'message': 'Form title is required.'
            }, status=400)

        if not isinstance(fields, list):
            return JsonResponse({
                'success': False,
                'message': 'Invalid form fields.'
            }, status=400)

        if status not in ['draft', 'published']:
            return JsonResponse({
                'success': False,
                'message': 'Invalid form status.'
            }, status=400)

        if form_id:
            form = DynamicForm.objects.filter(
                id=form_id,
                created_by=request.user
            ).first()

            if not form:
                return JsonResponse({
                    'success': False,
                    'message': 'Form not found.'
                }, status=404)

            form.title = title
            form.fields = fields
            form.status = status
            form.save()

        else:
            form = DynamicForm.objects.create(
                created_by=request.user,
                title=title,
                fields=fields,
                status=status
            )

        return JsonResponse({
            'success': True,
            'message': 'Form saved successfully.',
            'form': {
                'id': form.id,
                'name': form.title,
                'status': form.status,
                'public_id': str(form.public_id)
            }
        })

    except json.JSONDecodeError:
        return JsonResponse({
            'success': False,
            'message': 'Invalid JSON data.'
        }, status=400)

    except Exception as e:
        return JsonResponse({
            'success': False,
            'message': str(e)
        }, status=500)



def public_form(request, public_id):
    form = get_object_or_404(
        DynamicForm,
        public_id=public_id,
        status='published'
    )

    context = {
        'form': form,
        'fields': form.fields,
    }

    return render(
        request,
        'dynamic_form_builder/public_form.html',
        context
    )




@require_POST
def submit_public_form(request, public_id):
    form = get_object_or_404(
        DynamicForm,
        public_id=public_id,
        status='published'
    )

    response_data = {}
    errors = []

    for index, field in enumerate(form.fields or []):
        field_type = field.get('type', 'text')
        label = field.get('label') or f'Field {index + 1}'
        required = field.get('required') in [True, 'true']

        if field_type == 'checkbox':
            value = [
                request.POST.get(f'field_{index}_{option_index}', '')
                for option_index, option in enumerate(
                    (field.get('options') or '').split(',')
                )
                if request.POST.get(f'field_{index}_{option_index}')
            ]

        else:
            value = request.POST.get(f'field_{index}', '').strip()

        if required and not value:
            errors.append(f'{label} is required.')

        response_data[label] = value

    if errors:
        return render(
            request,
            'dynamic_form_builder/public_form.html',
            {
                'form': form,
                'fields': form.fields,
                'errors': errors,
            }
        )

    respondent_name = ''
    respondent_email = ''

    for index, field in enumerate(form.fields or []):
        label = (field.get('label') or '').lower()
        value = response_data.get(field.get('label') or f'Field {index + 1}', '')

        if 'name' in label and isinstance(value, str):
            respondent_name = value

        if field.get('type') == 'email':
            respondent_email = value

    FormSubmission.objects.create(
        form=form,
        respondent_name=respondent_name,
        respondent_email=respondent_email,
        response_data=response_data,
    )

    return render(
        request,
        'dynamic_form_builder/public_form.html',
        {
            'form': form,
            'fields': form.fields,
            'success': True,
        }
    )



@login_required
@require_POST
def update_submission_status(request, submission_id):

    try:
        data = json.loads(request.body)
        new_status = data.get('status', '').lower()

        if new_status not in ['pending', 'approved', 'rejected']:
            return JsonResponse({
                'success': False,
                'message': 'Invalid submission status.'
            }, status=400)

        submission = get_object_or_404(
            FormSubmission,
            id=submission_id,
            form__created_by=request.user
        )

        submission.status = new_status
        submission.save(update_fields=['status'])

        return JsonResponse({
            'success': True,
            'message': 'Submission status updated successfully.',
            'submission': {
                'id': submission.id,
                'status': submission.status.capitalize()
            }
        })

    except json.JSONDecodeError:
        return JsonResponse({
            'success': False,
            'message': 'Invalid JSON data.'
        }, status=400)



@login_required
@require_POST
def submit_preview_form(request):
    try:
        data = json.loads(request.body)

        form_id = data.get('form_id')
        answers = data.get('answers', {})

        if not form_id or not isinstance(answers, dict):
            return JsonResponse({
                'success': False,
                'message': 'Invalid form data.'
            }, status=400)

        form = get_object_or_404(
            DynamicForm,
            id=form_id,
            created_by=request.user
        )

        response_data = {}
        respondent_name = ''
        respondent_email = ''

        for field in form.fields:
            field_type = field.get('type', '')
            field_id = field.get('id')
            label = field.get('label', 'Untitled Field')
            required = str(field.get('required', '')).lower() == 'true'

            if field_type in ['heading', 'paragraph', 'divider']:
                continue

            value = answers.get(str(field_id), '')

            if required and (
                value is None or value == '' or value == []
            ):
                return JsonResponse({
                    'success': False,
                    'message': f'{label} is required.'
                }, status=400)

            response_data[label] = value

            if 'name' in label.lower() and not respondent_name:
                respondent_name = str(value)

            if (
                field_type == 'email'
                or 'email' in label.lower()
            ):
                respondent_email = str(value)

        submission = FormSubmission.objects.create(
            form=form,
            respondent_name=respondent_name,
            respondent_email=respondent_email,
            response_data=response_data,
            is_test=False
        )

        return JsonResponse({
            'success': True,
            'message': 'Test registration submitted successfully.',
            'submission': {
                'id': submission.id,
                'status': submission.status.capitalize(),
                'respondent_name': submission.respondent_name,
                'respondent_email': submission.respondent_email,
                'submitted_at': submission.submitted_at.isoformat(),
                'form': form.title
            }
        })

    except json.JSONDecodeError:
        return JsonResponse({
            'success': False,
            'message': 'Invalid JSON data.'
        }, status=400)
