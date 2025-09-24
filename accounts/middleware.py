from django.conf import settings
from django.shortcuts import redirect
from django.urls import reverse


class LoginRequiredMiddleware:
    """Redirect unauthenticated users to login for all pages except exemptions."""

    def __init__(self, get_response):
        self.get_response = get_response
        self.login_url = reverse('login')
        # Patterns to bypass auth
        self.exempt_prefixes = getattr(
            settings,
            'LOGIN_EXEMPT_URLS',
            [
                '/admin/',
                '/accounts/',  # django auth URLs (login, logout, reset, etc.)
                '/comptes/signup/',
                settings.STATIC_URL,
                settings.MEDIA_URL,
            ],
        )

    def __call__(self, request):
        path = request.path

        if request.user.is_authenticated:
            return self.get_response(request)

        # Allow exempted URL prefixes
        for prefix in self.exempt_prefixes:
            if prefix and path.startswith(prefix):
                return self.get_response(request)

        # Prevent redirect loop
        if path == self.login_url:
            return self.get_response(request)

        return redirect(f"{self.login_url}?next={path}")


