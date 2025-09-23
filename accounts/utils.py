from functools import wraps
from django.contrib import messages
from django.shortcuts import redirect


def role_required(*allowed_roles):
    def decorator(view_func):
        @wraps(view_func)
        def _wrapped(request, *args, **kwargs):
            profile = getattr(request.user, 'profile', None)
            role = getattr(profile, 'role', None)
            if not request.user.is_authenticated or role not in allowed_roles:
                messages.error(request, "Accès refusé.")
                return redirect('home')
            return view_func(request, *args, **kwargs)
        return _wrapped
    return decorator


