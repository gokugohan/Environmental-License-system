from django.shortcuts import render, redirect
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils.translation import gettext_lazy as _
from .forms import UserRegistrationForm, UserLoginForm, UserProfileForm
from .models import User


from django.utils import timezone
from apps.core.models import SiteSettings

def register(request):
    if request.user.is_authenticated:
        return redirect('licenses:dashboard')
    
    settings = SiteSettings.get()
    now = timezone.now()
    registration_open = settings.registration_enabled
    
    if settings.registration_start_date and now < settings.registration_start_date:
        registration_open = False
    if settings.registration_end_date and now > settings.registration_end_date:
        registration_open = False

    if request.method == 'POST':
        if not registration_open:
            messages.error(request, _('Registration is currently closed.'))
            return redirect('accounts:register')
            
        form = UserRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            # Stop auto-login since account is inactive
            messages.success(request, _('Account created successfully. Your account is currently inactive and must be activated by an administrator before you can log in.'))
            return redirect('accounts:login')
    else:
        form = UserRegistrationForm()
    
    return render(request, 'accounts/register.html', {
        'form': form,
        'registration_open': registration_open,
        'settings': settings,
    })


def user_login(request):
    if request.user.is_authenticated:
        return redirect('licenses:dashboard')
    if request.method == 'POST':
        form = UserLoginForm(request, data=request.POST)
        if form.is_valid():
            username = form.cleaned_data.get('username')
            password = form.cleaned_data.get('password')
            # Support login with email
            if '@' in username:
                try:
                    user_obj = User.objects.get(email=username)
                    username = user_obj.username
                except User.DoesNotExist:
                    pass
            user = authenticate(request, username=username, password=password)
            if user is not None:
                login(request, user)
                next_url = request.GET.get('next', 'licenses:dashboard')
                messages.success(request, _('Welcome back, %(name)s!') % {'name': user.get_full_name_or_username()})
                return redirect(next_url)
    else:
        form = UserLoginForm(request)
    return render(request, 'accounts/login.html', {'form': form})


@login_required
def user_logout(request):
    logout(request)
    messages.info(request, _('You have been logged out.'))
    return redirect('core:home')


@login_required
def profile(request):
    if request.method == 'POST':
        form = UserProfileForm(request.POST, request.FILES, instance=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, _('Profile updated successfully.'))
            return redirect('accounts:profile')
    else:
        form = UserProfileForm(instance=request.user)
    return render(request, 'accounts/profile.html', {'form': form})
