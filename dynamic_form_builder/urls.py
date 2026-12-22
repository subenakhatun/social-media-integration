
from django.urls import path
from . import views

app_name = 'dynamic_form_builder'

urlpatterns = [
    path('', views.builder_dashboard, name='builder'),
    path('save/', views.save_form, name='save_form'),

    path(
        'submission/<int:submission_id>/status/',
        views.update_submission_status,
        name='update_submission_status'
    ),

    path('public/<uuid:public_id>/', views.public_form, name='public_form'),
    path(
        'public/<uuid:public_id>/submit/',
        views.submit_public_form,
        name='submit_public_form'
    ),
    path(
        'preview-submit/',
        views.submit_preview_form,
        name='submit_preview_form'
    ),
]
