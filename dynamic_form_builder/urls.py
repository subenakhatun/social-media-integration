from django.urls import path
from . import views

app_name = 'dynamic_form_builder'

urlpatterns = [
    path('', views.builder_dashboard, name='builder'),
]