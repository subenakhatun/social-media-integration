
from django.shortcuts import render
from django.contrib.auth.decorators import login_required


@login_required
def builder_dashboard(request):
    return render(
        request,
        'dynamic_form_builder/builder.html'
    )