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


# ─── Settings Landing ──────────────────────────────────────────────────────────

@login_required
def settings_page(request):
    """Settings landing page — redirects to landing."""
    return redirect('core:settings_landing')


@login_required
def settings_landing(request):
    """Admin settings overview — 4 category tiles."""
    if not _admin_required(request):
        messages.error(request, _('You do not have permission to access site settings.'))
        return redirect('licenses:dashboard')

    return render(request, 'core/settings_landing.html', {
        'muni_count':     Municipality.objects.count(),
        'post_count':     AdministrativePost.objects.count(),
        'suku_count':     Suku.objects.count(),
        'user_count':     User.objects.count(),
        'category_count': LicenseCategory.objects.count(),
        'type_count':     LicenseType.objects.filter(is_active=True).count(),
    })


# ─── Site Configuration ────────────────────────────────────────────────────────

@login_required
def settings_site(request):
    """Site settings (branding, contact, email, map, content, SEO)."""
    if not _admin_required(request):
        messages.error(request, _('You do not have permission to access site settings.'))
        return redirect('licenses:dashboard')

    site_settings = SiteSettings.get()

    if request.method == 'POST':
        form = SiteSettingsForm(request.POST, request.FILES, instance=site_settings)
        if form.is_valid():
            form.save()
            from django.core.cache import cache
            cache.delete('site_settings')
            messages.success(request, _('Site settings saved successfully.'))
            return redirect('core:settings_site')
        else:
            messages.error(request, _('Please correct the errors below.'))
    else:
        form = SiteSettingsForm(instance=site_settings)

    return render(request, 'core/settings_site.html', {
        'form': form,
        'site_settings': site_settings,
        'current_section': 'site',
    })


# ─── Geography Settings ────────────────────────────────────────────────────────

@login_required
def settings_geography(request):
    """Geography master data — Municipality / Administrative Post / Suku."""
    if not _admin_required(request):
        messages.error(request, _('You do not have permission to access site settings.'))
        return redirect('licenses:dashboard')

    municipalities = Municipality.objects.prefetch_related('posts__sukus').order_by('name')
    return render(request, 'core/settings_geography.html', {
        'municipalities': municipalities,
        'muni_count':     Municipality.objects.count(),
        'post_count':     AdministrativePost.objects.count(),
        'suku_count':     Suku.objects.count(),
        'current_section': 'geography',
    })


# ─── User Settings ─────────────────────────────────────────────────────────────

@login_required
def settings_users(request):
    """System user management."""
    if not _admin_required(request):
        messages.error(request, _('You do not have permission to access site settings.'))
        return redirect('licenses:dashboard')

    users = User.objects.all().order_by('-date_joined')
    role_stats = [
        ('applicant', _('Applicant'),           users.filter(user_type='applicant').count(),  'secondary', 'bi-person'),
        ('staff',     _('Staff'),               users.filter(user_type='staff').count(),       'primary',   'bi-person-badge'),
        ('inspector', _('Inspector'),           users.filter(user_type='inspector').count(),   'info',      'bi-search'),
        ('director',  _('Director / Approver'), users.filter(user_type='director').count(),    'success',   'bi-person-check'),
        ('admin',     _('Administrator'),       users.filter(user_type='admin').count(),       'danger',    'bi-shield-check'),
    ]
    return render(request, 'core/settings_users.html', {
        'users':             users,
        'user_count':        users.count(),
        'role_stats':        role_stats,
        'user_type_choices': User.USER_TYPE_CHOICES,
        'current_section':   'users',
    })


# ─── License Configuration Settings ───────────────────────────────────────────

@login_required
def settings_licenses(request):
    """License categories and types configuration."""
    if not _admin_required(request):
        messages.error(request, _('You do not have permission to access site settings.'))
        return redirect('licenses:dashboard')

    categories = LicenseCategory.objects.prefetch_related('types').order_by('order', 'name')
    return render(request, 'core/settings_licenses.html', {
        'categories':      categories,
        'category_count':  categories.count(),
        'type_count':      LicenseType.objects.count(),
        'active_type_count': LicenseType.objects.filter(is_active=True).count(),
        'current_section': 'licenses',
        'risk_levels':     LicenseType.RISK_LEVELS,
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
    if not _admin_required(request):
        return JsonResponse({'error': 'Forbidden'}, status=403)
    if request.user.pk == pk:
        return JsonResponse({'error': _('You cannot delete your own account.')}, status=400)
    user = get_object_or_404(User, pk=pk)
    user.delete()
    return JsonResponse({'ok': True})


# ─── License Category CRUD (AJAX) ──────────────────────────────────────────────

@login_required
@require_http_methods(['POST'])
def license_category_create(request):
    if not _admin_required(request):
        return JsonResponse({'error': 'Forbidden'}, status=403)
    data = json.loads(request.body)
    name = data.get('name', '').strip()
    code = data.get('code', '').strip().upper()
    if not name or not code:
        return JsonResponse({'error': _('Name and code are required.')}, status=400)
    if LicenseCategory.objects.filter(code=code).exists():
        return JsonResponse({'error': _('A category with this code already exists.')}, status=400)
    obj = LicenseCategory.objects.create(
        name=name,
        code=code,
        name_pt=data.get('name_pt', '').strip(),
        name_tet=data.get('name_tet', '').strip(),
        description=data.get('description', '').strip(),
        icon=data.get('icon', 'bi-file-earmark-check').strip() or 'bi-file-earmark-check',
        is_active=bool(data.get('is_active', True)),
        order=int(data.get('order', 0) or 0),
    )
    return JsonResponse({
        'id': obj.pk, 'name': obj.name, 'code': obj.code,
        'icon': obj.icon, 'is_active': obj.is_active, 'order': obj.order,
        'type_count': 0,
    })


@login_required
@require_http_methods(['POST'])
def license_category_update(request, pk):
    if not _admin_required(request):
        return JsonResponse({'error': 'Forbidden'}, status=403)
    obj = get_object_or_404(LicenseCategory, pk=pk)
    data = json.loads(request.body)
    if 'name' in data:
        obj.name = data['name'].strip()
    if 'code' in data:
        new_code = data['code'].strip().upper()
        if new_code != obj.code and LicenseCategory.objects.filter(code=new_code).exists():
            return JsonResponse({'error': _('A category with this code already exists.')}, status=400)
        obj.code = new_code
    if 'name_pt' in data:
        obj.name_pt = data['name_pt'].strip()
    if 'name_tet' in data:
        obj.name_tet = data['name_tet'].strip()
    if 'description' in data:
        obj.description = data['description'].strip()
    if 'icon' in data:
        obj.icon = data['icon'].strip() or 'bi-file-earmark-check'
    if 'is_active' in data:
        obj.is_active = bool(data['is_active'])
    if 'order' in data:
        obj.order = int(data['order'] or 0)
    obj.save()
    return JsonResponse({
        'id': obj.pk, 'name': obj.name, 'code': obj.code,
        'icon': obj.icon, 'is_active': obj.is_active, 'order': obj.order,
        'type_count': obj.types.count(),
    })


@login_required
@require_http_methods(['DELETE'])
def license_category_delete(request, pk):
    if not _admin_required(request):
        return JsonResponse({'error': 'Forbidden'}, status=403)
    obj = get_object_or_404(LicenseCategory, pk=pk)
    if obj.types.exists():
        return JsonResponse(
            {'error': _('Cannot delete category with existing license types. Remove or reassign them first.')},
            status=400,
        )
    obj.delete()
    return JsonResponse({'ok': True})


# ─── License Type CRUD (AJAX) ──────────────────────────────────────────────────

@login_required
@require_http_methods(['POST'])
def license_type_create(request):
    if not _admin_required(request):
        return JsonResponse({'error': 'Forbidden'}, status=403)
    data = json.loads(request.body)
    name = data.get('name', '').strip()
    code = data.get('code', '').strip().upper()
    category_id = data.get('category_id')
    if not name or not code or not category_id:
        return JsonResponse({'error': _('Name, code and category are required.')}, status=400)
    if LicenseType.objects.filter(code=code).exists():
        return JsonResponse({'error': _('A license type with this code already exists.')}, status=400)
    category = get_object_or_404(LicenseCategory, pk=category_id)
    valid_risks = [r[0] for r in LicenseType.RISK_LEVELS]
    risk = data.get('risk_level', 'medium')
    if risk not in valid_risks:
        risk = 'medium'
    obj = LicenseType.objects.create(
        category=category,
        name=name,
        code=code,
        name_pt=data.get('name_pt', '').strip(),
        name_tet=data.get('name_tet', '').strip(),
        description=data.get('description', '').strip(),
        risk_level=risk,
        fee_amount=data.get('fee_amount', 0) or 0,
        processing_days=int(data.get('processing_days', 30) or 30),
        validity_years=int(data.get('validity_years', 1) or 1),
        required_documents=data.get('required_documents', '').strip(),
        is_active=bool(data.get('is_active', True)),
    )
    return JsonResponse({
        'id': obj.pk, 'name': obj.name, 'code': obj.code,
        'category_id': obj.category_id, 'category_name': obj.category.name,
        'fee_amount': str(obj.fee_amount),
        'risk_level': obj.risk_level, 'risk_display': obj.get_risk_level_display(),
        'processing_days': obj.processing_days,
        'validity_years': obj.validity_years,
        'is_active': obj.is_active,
    })


@login_required
@require_http_methods(['POST'])
def license_type_update(request, pk):
    if not _admin_required(request):
        return JsonResponse({'error': 'Forbidden'}, status=403)
    obj = get_object_or_404(LicenseType, pk=pk)
    data = json.loads(request.body)
    if 'name' in data:
        obj.name = data['name'].strip()
    if 'code' in data:
        new_code = data['code'].strip().upper()
        if new_code != obj.code and LicenseType.objects.filter(code=new_code).exists():
            return JsonResponse({'error': _('A license type with this code already exists.')}, status=400)
        obj.code = new_code
    if 'category_id' in data:
        obj.category = get_object_or_404(LicenseCategory, pk=data['category_id'])
    if 'name_pt' in data:
        obj.name_pt = data['name_pt'].strip()
    if 'name_tet' in data:
        obj.name_tet = data['name_tet'].strip()
    if 'description' in data:
        obj.description = data['description'].strip()
    if 'risk_level' in data:
        valid_risks = [r[0] for r in LicenseType.RISK_LEVELS]
        if data['risk_level'] in valid_risks:
            obj.risk_level = data['risk_level']
    if 'fee_amount' in data:
        obj.fee_amount = data['fee_amount'] or 0
    if 'processing_days' in data:
        obj.processing_days = int(data['processing_days'] or 30)
    if 'validity_years' in data:
        obj.validity_years = int(data['validity_years'] or 1)
    if 'required_documents' in data:
        obj.required_documents = data['required_documents'].strip()
    if 'is_active' in data:
        obj.is_active = bool(data['is_active'])
    obj.save()
    return JsonResponse({
        'id': obj.pk, 'name': obj.name, 'code': obj.code,
        'category_id': obj.category_id, 'category_name': obj.category.name,
        'fee_amount': str(obj.fee_amount),
        'risk_level': obj.risk_level, 'risk_display': obj.get_risk_level_display(),
        'processing_days': obj.processing_days,
        'validity_years': obj.validity_years,
        'is_active': obj.is_active,
    })


@login_required
@require_http_methods(['DELETE'])
def license_type_delete(request, pk):
    if not _admin_required(request):
        return JsonResponse({'error': 'Forbidden'}, status=403)
    obj = get_object_or_404(LicenseType, pk=pk)
    if obj.applications.exists():
        return JsonResponse(
            {'error': _('Cannot delete a license type that has existing applications.')},
            status=400,
        )
    obj.delete()
    return JsonResponse({'ok': True})
