from revoraapp.models import Userpost

def global_user_posts(request):
    posts = Userpost.objects.all().order_by('-created_at')
    is_employer = False
    is_seeker = False
    if request.user.is_authenticated:
        is_employer = hasattr(request.user, 'company_profile')
        is_seeker = hasattr(request.user, 'seeker_profile')
    return {
        'global_posts': posts,
        'is_employer': is_employer,
        'is_seeker': is_seeker
    }