from django.shortcuts import render, HttpResponse, redirect
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from django.contrib.auth import login, authenticate, logout
from django.contrib import messages
from datetime import datetime
from django.db.models import Q
from django.contrib.auth.models import User
from revoraapp.models import Contact, UserDetails, Userpost, CompanyProfile, JobPosting, JobApplication, Follower, ChatMessage
from revoraapp.forms import UserDetailsForm, UserpostForm, CustomSignupForm, JobPostingForm, JobApplicationForm
from django.core.mail import send_mail
from django.contrib.auth.decorators import login_required
from django.conf import settings


def send_application_status_email(application):
    # Try all possible email sources
    seeker_email = (
        application.applicant.email  # UserDetails.email
        or application.applicant.user.email  # Django User.email
    )
    if not seeker_email:
        print(f"[EMAIL WARNING] No email found for applicant: {application.applicant.name}")
        return False

    if application.status == 'Accepted':
        subject = f"Application Accepted: {application.job.title}"
        message = (
            f"Hi {application.applicant.name},\n\n"
            f"Congratulations! Your application for the position of "
            f"'{application.job.title}' at {application.job.employer.company_name} "
            "has been accepted.\n\n"
            "Please keep an eye on your account or email for the next steps."
        )
    elif application.status == 'Rejected':
        subject = f"Application Status Update: {application.job.title}"
        message = (
            f"Hi {application.applicant.name},\n\n"
            f"Thank you for applying for the position of '{application.job.title}' "
            f"at {application.job.employer.company_name}.\n\n"
            "After reviewing your application, the employer has decided to move "
            "forward with other candidates."
        )
    else:
        return False

    try:
        send_mail(
            subject=subject,
            message=message,
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[seeker_email],
            fail_silently=False,
        )
        return True
    except Exception as e:
        print(f"[EMAIL ERROR] Failed to send email: {e}")
        return False


# Create your views here.
def index(request):
    jobs = JobPosting.objects.filter(is_active=True)

    query = request.GET.get('q')
    location = request.GET.get('location')

    if query:
        jobs = jobs.filter(title__icontains=query)
    if location:
        jobs = jobs.filter(location__icontains=location)

    jobs = jobs.order_by('-created_at')
    return render(request, 'index.html', {'jobs': jobs})


def about(request):
    return render(request, 'about.html')


def contact(request):
    if request.method == "POST":
        email = request.POST.get('email')
        phone = request.POST.get('phone')
        desc = request.POST.get('desc')

        user_profile = None
        if request.user.is_authenticated:
            user_profile = getattr(request.user, 'seeker_profile', None)

        contact = Contact(user=user_profile, email=email, phone=phone, desc=desc, date=datetime.today())
        contact.save()
        if not email or not desc:
            return HttpResponse("Please fill all fields.")
        return redirect('success')
    return render(request, 'contact.html')


def services(request):
    return render(request, 'services.html')


def signup(request):
    if request.user.is_authenticated:
        return redirect('index')

    if request.method == "POST":
        form = CustomSignupForm(request.POST)
        if form.is_valid():
            user = form.save()
            role = form.cleaned_data.get('role')
            if role == 'seeker':
                UserDetails.objects.create(user=user, name=user.username, email=user.email)
            elif role == 'employer':
                CompanyProfile.objects.create(user=user, company_name=user.username, email=user.email)
            login(request, user)
            return redirect('dashboard')
    else:
        form = CustomSignupForm()
    return render(request, 'signup.html', {'form': form})


def signin(request):
    if request.user.is_authenticated:
        return redirect('index')
    if request.method == 'POST':
        form = AuthenticationForm(data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            return redirect('dashboard')
        else:
            messages.error(request, "Invalid username or password")
    else:
        form = AuthenticationForm()
    return render(request, 'signin.html', {'form': form})


def signout(request):
    logout(request)
    return redirect('signin')


@login_required
def post_user_details(request):
    try:
        profile = request.user.seeker_profile
    except Exception:
        profile = None

    if request.method == 'POST':
        form = UserDetailsForm(request.POST, request.FILES, instance=profile)
        if form.is_valid():
            new_profile = form.save(commit=False)
            new_profile.user = request.user
            new_profile.save()
            # Always sync email to Django User model
            email_to_sync = new_profile.email or request.user.email
            if email_to_sync and request.user.email != email_to_sync:
                request.user.email = email_to_sync
                request.user.save(update_fields=['email'])
            return redirect('success')
    else:
        initial_data = {}
        if not profile or not profile.email:
            initial_data['email'] = request.user.email
        form = UserDetailsForm(instance=profile, initial=initial_data)
    return render(request, 'post_details.html', {'form': form})


def success(request):
    return render(request, 'success.html')


def create_post(request):
    if request.method == 'POST':
        form = UserpostForm(request.POST, request.FILES)
        if form.is_valid():
            post = form.save(commit=False)
            post.user = request.user
            post.save()
            return redirect('user_posts')
        return render(request, "create_post.html", {'form': form})
    else:
        form = UserpostForm()
    return render(request, "create_post.html", {'form': form})


def user_posts(request):
    posts = Userpost.objects.all().order_by('-created_at')
    return render(request, "user_posts.html", {"posts": posts})


@login_required
def create_job(request):
    if not hasattr(request.user, 'company_profile'):
        return HttpResponse("Only employers can post jobs.", status=403)

    if request.method == 'POST':
        form = JobPostingForm(request.POST)
        if form.is_valid():
            job = form.save(commit=False)
            job.employer = request.user.company_profile
            job.save()

            # Send Email Alert to all Followers
            followers = job.employer.followers.all()
            for follower in followers:
                seeker_email = follower.job_seeker.email
                if seeker_email:
                    send_mail(
                        subject=f"New Job Posted by {job.employer.company_name}",
                        message=f"{job.employer.company_name} has just posted a new job: {job.title}.\nLocation: {job.location}\nApply now!",
                        from_email=settings.DEFAULT_FROM_EMAIL,
                        recipient_list=[seeker_email],
                    )
            return redirect('dashboard')
    else:
        form = JobPostingForm()
    return render(request, 'create_job.html', {'form': form})


@login_required
def apply_job(request, job_id):
    if not hasattr(request.user, 'seeker_profile'):
        return HttpResponse("Only job seekers can apply.", status=403)

    job = JobPosting.objects.get(id=job_id)
    if request.method == 'POST':
        form = JobApplicationForm(request.POST, request.FILES)
        if form.is_valid():
            application = form.save(commit=False)
            application.job = job
            application.applicant = request.user.seeker_profile
            application.save()

            # Send Email Notification to Company
            company_email = job.employer.email
            if company_email:
                send_mail(
                    subject=f"New Application for {job.title}",
                    message=f"You have received a new application from {request.user.seeker_profile.name} for the position '{job.title}'.",
                    from_email=settings.DEFAULT_FROM_EMAIL,
                    recipient_list=[company_email],
                )
            return redirect('dashboard')
    else:
        form = JobApplicationForm()
    return render(request, 'apply_job.html', {'form': form, 'job': job})


@login_required
def follow_company(request, company_id):
    if not hasattr(request.user, 'seeker_profile'):
        return HttpResponse("Only job seekers can follow companies.", status=403)

    company = CompanyProfile.objects.get(id=company_id)
    Follower.objects.get_or_create(job_seeker=request.user.seeker_profile, company=company)
    return redirect('index')


@login_required
def dashboard(request):
    if hasattr(request.user, 'company_profile'):
        jobs = request.user.company_profile.jobs.all()
        return render(request, 'employer_dashboard.html', {'jobs': jobs})
    elif hasattr(request.user, 'seeker_profile'):
        applications = request.user.seeker_profile.applications.all()
        return render(request, 'seeker_dashboard.html', {'applications': applications})
    else:
        return redirect('index')


@login_required
def applicant_profile(request, application_id):
    if not hasattr(request.user, 'company_profile'):
        return HttpResponse("Unauthorized: Only employers can view applications.", status=403)

    application = JobApplication.objects.get(id=application_id)
    if application.job.employer != request.user.company_profile:
        return HttpResponse("Unauthorized: This application is not for your company.", status=403)

    if request.method == 'POST':
        new_status = request.POST.get('status')
        if new_status in dict(JobApplication.STATUS_CHOICES):
            previous_status = application.status
            application.status = new_status
            application.save()

            if new_status != previous_status and new_status in ['Accepted', 'Rejected']:
                email_sent = send_application_status_email(application)
                if email_sent:
                    messages.success(request, f"Applicant notified by email about the {new_status.lower()} decision.")
                else:
                    messages.warning(request, "Status updated, but no applicant email is saved, so no email was sent.")

            return redirect('dashboard')

    return render(request, 'applicant_profile.html', {'application': application})


@login_required
def inbox(request):
    all_messages = ChatMessage.objects.filter(Q(sender=request.user) | Q(receiver=request.user)).order_by('-timestamp')

    chat_partners = []
    seen_ids = set()
    for msg in all_messages:
        user_obj = msg.receiver if msg.sender == request.user else msg.sender
        if user_obj.id not in seen_ids:
            chat_partners.append(user_obj)
            seen_ids.add(user_obj.id)

    return render(request, 'inbox.html', {'chat_partners': chat_partners})


@login_required
def chat_thread(request, user_id):
    other_user = User.objects.get(id=user_id)

    if request.method == 'POST':
        content = request.POST.get('content')
        if content:
            ChatMessage.objects.create(
                sender=request.user,
                receiver=other_user,
                content=content
            )
            return redirect('chat_thread', user_id=user_id)

    thread_messages = ChatMessage.objects.filter(
        (Q(sender=request.user) & Q(receiver=other_user)) |
        (Q(sender=other_user) & Q(receiver=request.user))
    ).order_by('timestamp')

    ChatMessage.objects.filter(sender=other_user, receiver=request.user, is_read=False).update(is_read=True)

    return render(request, 'chat_thread.html', {'messages': thread_messages, 'other_user': other_user})
