from django.shortcuts import redirect
from finder.models import UserProfile
from functools import wraps


def admin_required(view_func):

    @wraps(view_func)
    def wrapper(request, *args, **kwargs):

        print("USER:", request.user)
        print("AUTHENTICATED:", request.user.is_authenticated)

        if not request.user.is_authenticated:
            print("NOT LOGGED IN")
            return redirect('user_login')

        try:
            profile = UserProfile.objects.get(user=request.user)
            print("ROLE:", profile.role)

            if profile.role != "admin":
                print("NOT ADMIN")
                return redirect('/')

        except UserProfile.DoesNotExist:
            print("PROFILE NOT FOUND")
            return redirect('/')

        print("ACCESS GRANTED")
        return view_func(request, *args, **kwargs)

    return wrapper