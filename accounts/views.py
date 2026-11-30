from django.shortcuts import render, redirect
from django.contrib.auth import login
from django.contrib.auth.views import LoginView, LogoutView
from .forms import RegistrationForm
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import SellerApplication


def register(request):

    if request.method == 'POST':
        form = RegistrationForm(request.POST)

        if form.is_valid():
            user = form.save()
            login(request, user)

            return redirect('home')

    else:
        form = RegistrationForm()

    return render(request, 'accounts/register.html', {
        'form': form
    })


def home(request):
    return render(request, 'accounts/home.html')

@login_required
def seller_application(request):

    if request.user.role == 'SELLER':
        messages.info(request, 'You are already a seller.')
        return redirect('home')

    if request.method == 'POST':

        existing_application = SellerApplication.objects.filter(
            user=request.user,
            status='PENDING'
        ).exists()

        if existing_application:
            messages.warning(
                request,
                'You already have a pending application.'
            )
            return redirect('seller_application')

        reason = request.POST.get('reason', '').strip()

        SellerApplication.objects.create(
            user=request.user,
            reason=reason
        )

        messages.success(
            request,
            'Your seller application has been submitted.'
        )

        return redirect('home')

    return render(
        request,
        'accounts/seller_application.html'
    )