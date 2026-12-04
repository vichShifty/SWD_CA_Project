from django.contrib.auth import logout
from django.shortcuts import redirect


class AdminTwoFactorMiddleware:

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):

        if request.path.startswith('/admin/'):

            # Unauthenticated visitors must use ReWear login.
            if not request.user.is_authenticated:
                return redirect('login')

            # Only staff members can access Django Admin.
            if not request.user.is_staff:
                return redirect('home')

            # Staff members must enable 2FA first.
            if not request.user.totp_enabled:
                return redirect('setup_2fa')

            # If 2FA is enabled but not verified in this session,
            # log out and require a fresh login with 2FA.
            if not request.session.get('staff_2fa_verified'):
                logout(request)
                return redirect('login')

        return self.get_response(request)