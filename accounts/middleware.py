from django.contrib.auth import logout
from django.shortcuts import redirect
#--
class AdminTwoFactorMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        if request.path.startswith('/admin/'):
            if not request.user.is_authenticated:
                return redirect('login')
            if not request.user.is_staff:
                return redirect('home')
            if not request.user.totp_enabled:
                return redirect('setup_2fa')
            if not request.session.get('staff_2fa_verified'):
                logout(request)
                return redirect('login')
        return self.get_response(request)