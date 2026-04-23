import json
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse
from django.views.decorators.http import require_http_methods
from django.utils.translation import gettext_lazy as _
from apps.licenses.models import LicenseCategory, LicenseType, LicenseApplication, IssuedLicense
from apps.accounts.models import User
from .models import SiteSettings, Municipality, AdministrativePost, Suku
from .forms import SiteSettingsForm


def home(request):
    categories = LicenseCategory.objects.filter(is_active=True).prefetch_related('types')
    stats = {
        'total_applications': LicenseApplication.objects.count(),
        'issued_licenses': IssuedLicense.objects.filter(is_active=True).count(),
        'license_types': LicenseType.objects.filter(is_active=True).count(),
        'categories': categories.count(),
    }
    return render(request, 'core/home.html', {'categories': categories, 'stats': stats})


def about(request):
    return render(request, 'core/about.html')


def contact(request):
    return render(request, 'core/contact.html')


def manual(request):
    return render(request, 'core/manual.html')


def _admin_required(request):
    """Return True if user is admin/superuser, False otherwise."""
    return request.user.is_authenticated and (
        request.user.user_type == 'admin' or request.user.is_superuser
    )


@login_required
def settings_page(request):
    """Site settings management page – admin only."""
    if not _admin_required(request):
        messages.error(request, _('You do not have permission to access site settings.'))
        return redirect('licenses:dashboard')

    site_settings = SiteSettings.get()

    if request.method == 'POST':
        form = SiteSettingsForm(request.POST, request.FILES, instance=site_settings)
        if form.is_valid():
            form.save()
            messages.success(request, _('Site settings saved successfully.'))
            return redirect('core:settings')
        else:
            messages.error(request, _('Please correct the errors below.'))
    else:
        form = SiteSettingsForm(instance=site_settings)

    municipalities = Municipality.objects.prefetch_related('posts__sukus').order_by('name')
    users = User.objects.all().order_by('-date_joined')
    return render(request, 'core/settings.html', {
        'form': form,
        'site_settings': site_settings,
        'municipalities': municipalities,
        'muni_count': Municipality.objects.count(),
        'post_count': AdministrativePost.objects.count(),
        'suku_count': Suku.objects.count(),
        'users': users,
        'user_count': users.count(),
        'user_type_choices': User.USER_TYPE_CHOICES,
    })


# ─── Geography API (AJAX) ──────────────────────────────────────────────────────

@login_required
def get_posts(request):
    municipality_id = request.GET.get('municipality_id')
    posts = AdministrativePost.objects.filter(municipality_id=municipality_id).values('id', 'name')
    return JsonResponse(list(posts), safe=False)


@login_required
def get_sukus(request):
    post_id = request.GET.get('post_id')
    sukus = Suku.objects.filter(administrative_post_id=post_id).values('id', 'name')
    return JsonResponse(list(sukus), safe=False)



# ─── Municipality CRUD ──────────────────────────────────────────────────────────

@login_required
@require_http_methods(['POST'])
def municipality_create(request):
    if not _admin_required(request):
        return JsonResponse({'error': 'Forbidden'}, status=403)
    data = json.loads(request.body)
    name = data.get('name', '').strip()
    code = data.get('code', '').strip().upper()
    if not name or not code:
        return JsonResponse({'error': _('Name and code are required.')}, status=400)
    if Municipality.objects.filter(code=code).exists():
        return JsonResponse({'error': _('A municipality with this code already exists.')}, status=400)
    obj = Municipality.objects.create(name=name, code=code)
    return JsonResponse({'id': obj.pk, 'name': obj.name, 'code': obj.code})


@login_required
@require_http_methods(['POST'])
def municipality_update(request, pk):
    if not _admin_required(request):
        return JsonResponse({'error': 'Forbidden'}, status=403)
    obj = get_object_or_404(Municipality, pk=pk)
    data = json.loads(request.body)
    obj.name = data.get('name', obj.name).strip()
    obj.code = data.get('code', obj.code).strip().upper()
    obj.save()
    return JsonResponse({'id': obj.pk, 'name': obj.name, 'code': obj.code})


@login_required
@require_http_methods(['DELETE'])
def municipality_delete(request, pk):
    if not _admin_required(request):
        return JsonResponse({'error': 'Forbidden'}, status=403)
    obj = get_object_or_404(Municipality, pk=pk)
    obj.delete()
    return JsonResponse({'ok': True})


# ─── AdministrativePost CRUD ────────────────────────────────────────────────────

@login_required
@require_http_methods(['POST'])
def post_create(request):
    if not _admin_required(request):
        return JsonResponse({'error': 'Forbidden'}, status=403)
    data = json.loads(request.body)
    name = data.get('name', '').strip()
    code = data.get('code', '').strip().upper()
    municipality_id = data.get('municipality_id')
    if not name or not code or not municipality_id:
        return JsonResponse({'error': _('Name, code and municipality are required.')}, status=400)
    if AdministrativePost.objects.filter(code=code).exists():
        return JsonResponse({'error': _('An administrative post with this code already exists.')}, status=400)
    municipality = get_object_or_404(Municipality, pk=municipality_id)
    obj = AdministrativePost.objects.create(name=name, code=code, municipality=municipality)
    return JsonResponse({'id': obj.pk, 'name': obj.name, 'code': obj.code,
                         'municipality_id': obj.municipality_id,
                         'municipality_name': obj.municipality.name})


@login_required
@require_http_methods(['POST'])
def post_update(request, pk):
    if not _admin_required(request):
        return JsonResponse({'error': 'Forbidden'}, status=403)
    obj = get_object_or_404(AdministrativePost, pk=pk)
    data = json.loads(request.body)
    obj.name = data.get('name', obj.name).strip()
    obj.code = data.get('code', obj.code).strip().upper()
    if 'municipality_id' in data:
        obj.municipality = get_object_or_404(Municipality, pk=data['municipality_id'])
    obj.save()
    return JsonResponse({'id': obj.pk, 'name': obj.name, 'code': obj.code,
                         'municipality_id': obj.municipality_id,
                         'municipality_name': obj.municipality.name})


@login_required
@require_http_methods(['DELETE'])
def post_delete(request, pk):
    if not _admin_required(request):
        return JsonResponse({'error': 'Forbidden'}, status=403)
    obj = get_object_or_404(AdministrativePost, pk=pk)
    obj.delete()
    return JsonResponse({'ok': True})


# ─── Suku CRUD ──────────────────────────────────────────────────────────────────

@login_required
@require_http_methods(['POST'])
def suku_create(request):
    if not _admin_required(request):
        return JsonResponse({'error': 'Forbidden'}, status=403)
    data = json.loads(request.body)
    name = data.get('name', '').strip()
    code = data.get('code', '').strip().upper()
    post_id = data.get('administrative_post_id')
    if not name or not code or not post_id:
        return JsonResponse({'error': _('Name, code and administrative post are required.')}, status=400)
    if Suku.objects.filter(code=code).exists():
        return JsonResponse({'error': _('A suku with this code already exists.')}, status=400)
    post = get_object_or_404(AdministrativePost, pk=post_id)
    obj = Suku.objects.create(name=name, code=code, administrative_post=post)
    return JsonResponse({'id': obj.pk, 'name': obj.name, 'code': obj.code,
                         'administrative_post_id': obj.administrative_post_id,
                         'post_name': obj.administrative_post.name})


@login_required
@require_http_methods(['POST'])
def suku_update(request, pk):
    if not _admin_required(request):
        return JsonResponse({'error': 'Forbidden'}, status=403)
    obj = get_object_or_404(Suku, pk=pk)
    data = json.loads(request.body)
    obj.name = data.get('name', obj.name).strip()
    obj.code = data.get('code', obj.code).strip().upper()
    if 'administrative_post_id' in data:
        obj.administrative_post = get_object_or_404(AdministrativePost, pk=data['administrative_post_id'])
    obj.save()
    return JsonResponse({'id': obj.pk, 'name': obj.name, 'code': obj.code,
                         'administrative_post_id': obj.administrative_post_id,
                         'post_name': obj.administrative_post.name})


@login_required
@require_http_methods(['DELETE'])
def suku_delete(request, pk):
    if not _admin_required(request):
        return JsonResponse({'error': 'Forbidden'}, status=403)
    obj = get_object_or_404(Suku, pk=pk)
    obj.delete()
    return JsonResponse({'ok': True})


# ─── User Management API (AJAX) ─────────────────────────────────────────────────

@login_required
@require_http_methods(['POST'])
def user_create_api(request):
    """Create a new system user. Admin only."""
    if not _admin_required(request):
        return JsonResponse({'error': 'Forbidden'}, status=403)
    data = json.loads(request.body)
    username  = data.get('username', '').strip()
    email     = data.get('email', '').strip()
    password  = data.get('password', '').strip()
    user_type = data.get('user_type', 'applicant')
    first_name = data.get('first_name', '').strip()
    last_name  = data.get('last_name', '').strip()
    phone = data.get('phone', '').strip()
    organization = data.get('organization', '').strip()

    valid_types = [c[0] for c in User.USER_TYPE_CHOICES]
    if not username:
        return JsonResponse({'error': _('Username is required.')}, status=400)
    if User.objects.filter(username=username).exists():
        return JsonResponse({'error': _('Username already taken.')}, status=400)
    if email and User.objects.filter(email=email).exists():
        return JsonResponse({'error': _('Email already in use.')}, status=400)
    if not password or len(password) < 6:
        return JsonResponse({'error': _('Password must be at least 6 characters.')}, status=400)
    if user_type not in valid_types:
        return JsonResponse({'error': _('Invalid user type.')}, status=400)

    user = User.objects.create_user(
        username=username, email=email, password=password,
        user_type=user_type, first_name=first_name, last_name=last_name,
        phone=phone, organization=organization,
    )
    return JsonResponse({
        'id': user.pk,
        'username': user.username,
        'full_name': user.get_full_name_or_username(),
        'email': user.email,
        'user_type': user.user_type,
        'user_type_display': user.get_user_type_display(),
        'is_active': user.is_active,
        'date_joined': user.date_joined.strftime('%d %b %Y'),
    })


@login_required
@require_http_methods(['POST'])
def user_update_api(request, pk):
    """Update user details / role. Admin only."""
    if not _admin_required(request):
        return JsonResponse({'error': 'Forbidden'}, status=403)
    user = get_object_or_404(User, pk=pk)
    data = json.loads(request.body)

    if 'user_type' in data:
        valid_types = [c[0] for c in User.USER_TYPE_CHOICES]
        if data['user_type'] not in valid_types:
            return JsonResponse({'error': _('Invalid user type.')}, status=400)
        user.user_type = data['user_type']
    if 'is_active' in data:
        user.is_active = bool(data['is_active'])
    if 'first_name' in data:
        user.first_name = data['first_name'].strip()
    if 'last_name' in data:
        user.last_name = data['last_name'].strip()
    if 'email' in data:
        email = data['email'].strip()
        if email and User.objects.filter(email=email).exclude(pk=pk).exists():
            return JsonResponse({'error': _('Email already in use.')}, status=400)
        user.email = email
    if 'phone' in data:
        user.phone = data['phone'].strip()
    if 'organization' in data:
        user.organization = data['organization'].strip()
    if 'password' in data and data['password'].strip():
        if len(data['password'].strip()) < 6:
            return JsonResponse({'error': _('Password must be at least 6 characters.')}, status=400)
        user.set_password(data['password'].strip())

    user.save()
    return JsonResponse({
        'id': user.pk,
        'username': user.username,
        'full_name': user.get_full_name_or_username(),
        'email': user.email,
        'user_type': user.user_type,
        'user_type_display': user.get_user_type_display(),
        'is_active': user.is_active,
        'date_joined': user.date_joined.strftime('%d %b %Y'),
    })


@login_required
@require_http_methods(['DELETE'])
def user_delete_api(request, pk):
    """Delete a user. Cannot delete yourself."""
    if not _admin_required(request):
        return JsonResponse({'error': 'Forbidden'}, status=403)
    if request.user.pk == pk:
        return JsonResponse({'error': _('You cannot delete your own account.')}, status=400)
    user = get_object_or_404(User, pk=pk)
    user.delete()
    return JsonResponse({'ok': True})
