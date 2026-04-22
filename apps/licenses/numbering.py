"""
License number generation engine.

Supports configurable per-license-type templates with placeholder tokens.
Falls back to the built-in format if no active template is found.

Available tokens:
    {PREFIX}          - Template prefix string (e.g. 'ELS')
    {YEAR}            - 4-digit current year
    {YY}              - 2-digit current year
    {MONTH}           - 2-digit current month (zero-padded)
    {TYPE_CODE}       - License type code (e.g. 'AGR-COM')
    {CATEGORY_CODE}   - License category code (e.g. 'AGR')
    {MUN_CODE}        - Municipality code of the project (e.g. 'DIL')
    {SEQ}             - Auto-incremented sequence (padded by seq_padding)
    {SEQ:N}           - Sequence padded to N digits (overrides seq_padding)
"""
import re
from django.db import transaction
from django.utils import timezone


def render_template(template_obj, *, seq, type_code, category_code, mun_code):
    """
    Render a LicenseNumberTemplate with the given token values.
    The SEQ token honours both {SEQ} (uses template.seq_padding) and {SEQ:N}.
    """
    now = timezone.now()
    padding = template_obj.seq_padding

    rendered = template_obj.template

    # Handle {SEQ:N} first (explicit padding override)
    def replace_seq_n(m):
        n = int(m.group(1))
        return str(seq).zfill(n)

    rendered = re.sub(r'\{SEQ:(\d+)\}', replace_seq_n, rendered)

    # Standard substitutions
    subs = {
        '{PREFIX}':        template_obj.prefix,
        '{YEAR}':          str(now.year),
        '{YY}':            str(now.year)[-2:],
        '{MONTH}':         now.strftime('%m'),
        '{TYPE_CODE}':     type_code,
        '{CATEGORY_CODE}': category_code,
        '{MUN_CODE}':      mun_code or 'XX',
        '{SEQ}':           str(seq).zfill(padding),
    }
    for token, value in subs.items():
        rendered = rendered.replace(token, value)

    return rendered


def _next_sequence(prefix_key):
    """
    Atomically compute the next sequence number for a given prefix key.
    The prefix_key is the rendered template string WITHOUT the {SEQ} segment,
    used to query existing license numbers.
    """
    from apps.licenses.models import IssuedLicense
    with transaction.atomic():
        existing = (
            IssuedLicense.objects
            .select_for_update()
            .filter(license_number__startswith=prefix_key)
            .order_by('-license_number')
        )
        if not existing.exists():
            return 1
        # Find the highest numeric suffix among matching numbers
        max_seq = 0
        for lic in existing:
            # The suffix is everything after the prefix_key
            suffix = lic.license_number[len(prefix_key):]
            # Strip any non-digit characters (e.g. leading dash or slash)
            digits = re.sub(r'\D', '', suffix)
            if digits:
                try:
                    max_seq = max(max_seq, int(digits))
                except ValueError:
                    pass
        return max_seq + 1


def generate_license_number(application):
    """
    Generate a license number for the given LicenseApplication.

    1. Checks if the application's license type has an active template.
    2. Falls back to the built-in ELS-{TYPE_CODE}-{YEAR}-{SEQ:4} format.
    """
    license_type = application.license_type
    mun_code = application.municipality.code if application.municipality else 'XX'
    type_code = license_type.code
    category_code = (
        license_type.category.code
        if license_type.category_id else 'CAT'
    )

    # Try to find an active template for this license type
    try:
        tmpl = license_type.number_template
        if not tmpl.is_active:
            tmpl = None
    except Exception:
        tmpl = None

    if tmpl:
        # Build a prefix key: the rendered template with SEQ replaced by a
        # unique separator so we can find the matching prefix in the DB.
        now = timezone.now()
        prefix_key = tmpl.template
        # Remove the SEQ segment (and any surrounding separator) for prefix matching
        prefix_key = re.sub(r'[-/_]?\{SEQ(?::\d+)?\}', '', prefix_key)
        # Render all other tokens
        _stub = type('_stub', (), {
            'template': prefix_key,
            'prefix': tmpl.prefix,
            'seq_padding': tmpl.seq_padding,
        })()
        prefix_key = render_template(
            _stub, seq=0,
            type_code=type_code,
            category_code=category_code,
            mun_code=mun_code,
        ).rstrip('0').rstrip()

        seq = _next_sequence(prefix_key)
        return render_template(
            tmpl, seq=seq,
            type_code=type_code,
            category_code=category_code,
            mun_code=mun_code,
        )

    # ── Fallback: built-in format ────────────────────────────────────────────
    from apps.licenses.models import IssuedLicense
    year = timezone.now().year
    prefix = f'ELS-{type_code}-{year}-'
    with transaction.atomic():
        last = (
            IssuedLicense.objects
            .select_for_update()
            .filter(license_number__startswith=prefix)
            .order_by('license_number')
            .last()
        )
        if last:
            try:
                seq = int(last.license_number.split('-')[-1]) + 1
            except (ValueError, IndexError):
                seq = IssuedLicense.objects.filter(
                    license_number__startswith=prefix
                ).count() + 1
        else:
            seq = 1
        return f'{prefix}{str(seq).zfill(4)}'
