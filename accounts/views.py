
import base64
from io import BytesIO

import pyotp
import qrcode
import time
import hmac

from datetime import timedelta
from django.db import transaction
from django.utils import timezone
from .models import SellerApplication, TwoFactorLoginAttempt
from django.db.models import Q
from django.shortcuts import render, redirect
from django.contrib.auth import login, get_user_model
from django.contrib.auth.views import LogoutView
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .forms import RegistrationForm, TOTPCodeForm
from django.contrib.auth.forms import AuthenticationForm
from django.views.decorators.http import require_http_methods
from .forms import RegistrationForm, TOTPCodeForm

def user_login(request):

    if request.user.is_authenticated:
        return redirect('home')

    if request.method == 'POST':

        form = AuthenticationForm(
            request,
            data=request.POST
        )

        if form.is_valid():

            user = form.get_user()

            # Users without 2FA can log in normally.
            if not user.totp_enabled:
                login(request, user)
                return redirect('home')

            # A user with 2FA enabled must complete verification.
            if not user.totp_secret:
                messages.error(
                    request,
                    'Your 2FA configuration is incomplete. Contact the administrator.'
                )
                return redirect('login')

            # Prevent session fixation.
            request.session.cycle_key()

            request.session['pending_2fa_user_id'] = user.pk
            request.session['pending_2fa_backend'] = user.backend
            request.session['pending_2fa_attempts'] = 0

            # Give the pending authentication session a five-minute expiry.
            request.session.set_expiry(300)

            return redirect('verify_2fa')

    else:
        form = AuthenticationForm(request)

    return render(request, 'accounts/login.html', {
        'form': form
    })


@require_http_methods(["GET", "POST"])
def verify_2fa(request):

    user_id = request.session.get('pending_2fa_user_id')
    backend = request.session.get('pending_2fa_backend')

    if not user_id or not backend:
        messages.error(request, 'Please log in first.')
        return redirect('login')

    User = get_user_model()

    try:
        user = User.objects.get(pk=user_id)
    except User.DoesNotExist:
        request.session.flush()
        return redirect('login')

    if not user.totp_enabled or not user.totp_secret:
        request.session.flush()
        return redirect('login')

    # Retrieve persistent failed-attempt record.
    attempt_record, _ = TwoFactorLoginAttempt.objects.get_or_create(
        user=user
    )

    now = timezone.now()

    # Check whether the account is currently locked.
    if attempt_record.locked_until and attempt_record.locked_until > now:
        request.session.flush()

        messages.error(
            request,
            'Too many failed attempts. Please try again in 15 minutes.'
        )
        return redirect('login')

    # Clear an expired lockout.
    if attempt_record.locked_until and attempt_record.locked_until <= now:
        attempt_record.failed_attempts = 0
        attempt_record.locked_until = None
        attempt_record.save(
            update_fields=['failed_attempts', 'locked_until', 'updated_at']
        )

    if request.method == 'POST':

        form = TOTPCodeForm(request.POST)

        if form.is_valid():

            code = form.cleaned_data['code']
            totp = pyotp.TOTP(user.totp_secret)
            current_step = int(time.time() // totp.interval)

            matched_step = None

            for step in (
                current_step + 1,
                current_step,
                current_step - 1
            ):
                generated_code = totp.generate_otp(step)

                if hmac.compare_digest(generated_code, code):
                    matched_step = step
                    break

            code_accepted = False

            if matched_step is not None:

                updated = User.objects.filter(
                    pk=user.pk,
                    totp_enabled=True
                ).filter(
                    Q(totp_last_used_step__isnull=True) |
                    Q(totp_last_used_step__lt=matched_step)
                ).update(
                    totp_last_used_step=matched_step
                )

                code_accepted = updated == 1

            if code_accepted:

                # Reset persistent failed attempts after success.
                with transaction.atomic():
                    attempt_record = (
                        TwoFactorLoginAttempt.objects
                        .select_for_update()
                        .get(user=user)
                    )

                    attempt_record.failed_attempts = 0
                    attempt_record.locked_until = None
                    attempt_record.save(
                        update_fields=[
                            'failed_attempts',
                            'locked_until',
                            'updated_at'
                        ]
                    )

                request.session.pop('pending_2fa_user_id', None)
                request.session.pop('pending_2fa_backend', None)
                request.session.pop('pending_2fa_attempts', None)

                login(request, user, backend=backend)

                messages.success(
                    request,
                    'You have successfully logged in.'
                )

                return redirect('home')

            # Record failed verification in the database.
            with transaction.atomic():
                attempt_record = (
                    TwoFactorLoginAttempt.objects
                    .select_for_update()
                    .get(user=user)
                )

                attempt_record.failed_attempts += 1

                if attempt_record.failed_attempts >= 5:
                    attempt_record.locked_until = (
                        timezone.now() + timedelta(minutes=15)
                    )

                attempt_record.save(
                    update_fields=[
                        'failed_attempts',
                        'locked_until',
                        'updated_at'
                    ]
                )

                failed_attempts = attempt_record.failed_attempts

            if failed_attempts >= 5:
                request.session.flush()

                messages.error(
                    request,
                    'Too many incorrect codes. Your account is temporarily locked for 15 minutes.'
                )

                return redirect('login')

            remaining = 5 - failed_attempts

            form.add_error(
                'code',
                f'Invalid or already-used code. '
                f'{remaining} attempt(s) remaining.'
            )

    else:
        form = TOTPCodeForm()

    return render(request, 'accounts/verify_2fa.html', {
        'form': form
    })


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
def setup_2fa(request):
    user = request.user

    if user.totp_enabled:
        messages.info(request, 'Two-factor authentication is already enabled.')
        return redirect('home')

    # Generate a secret only if one does not already exist.
    if not user.totp_secret:
        user.totp_secret = pyotp.random_base32()
        user.save(update_fields=['totp_secret'])

    totp = pyotp.TOTP(user.totp_secret)

    provisioning_uri = totp.provisioning_uri(
        name=user.email or user.username,
        issuer_name='ReWear'
    )

    # Generate QR code.
    qr = qrcode.make(provisioning_uri)

    buffer = BytesIO()
    qr.save(buffer, format='PNG')

    qr_base64 = base64.b64encode(
        buffer.getvalue()
    ).decode('utf-8')

    if request.method == 'POST':
        form = TOTPCodeForm(request.POST)

        if form.is_valid():
            code = form.cleaned_data['code']

            if totp.verify(code, valid_window=1):
                user.totp_enabled = True
                user.save(update_fields=['totp_enabled'])

                messages.success(
                    request,
                    'Two-factor authentication has been enabled.'
                )

                return redirect('home')

            form.add_error('code', 'Invalid authentication code. Please try again.')

    else:
        form = TOTPCodeForm()

    return render(request, 'accounts/setup_2fa.html', {
        'form': form,
        'qr_code': qr_base64,
    })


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
