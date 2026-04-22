"""
PDF generation for the Environmental Licensing System.
Generates license certificates and application summaries using ReportLab.
"""
from io import BytesIO
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.units import mm
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle,
    HRFlowable, KeepTogether,
)
from reportlab.lib.utils import ImageReader
import os


def _hex_to_color(hex_str):
    """Convert hex color string to ReportLab color."""
    try:
        return colors.HexColor(hex_str)
    except Exception:
        return colors.HexColor('#1b5e20')


def _get_settings():
    from apps.core.models import SiteSettings
    return SiteSettings.get()


def _build_styles(primary_color, secondary_color):
    """Build a set of paragraph styles."""
    base = getSampleStyleSheet()

    styles = {
        'title': ParagraphStyle(
            'CertTitle',
            parent=base['Normal'],
            fontName='Helvetica-Bold',
            fontSize=20,
            textColor=primary_color,
            alignment=TA_CENTER,
            spaceAfter=4,
        ),
        'subtitle': ParagraphStyle(
            'CertSubtitle',
            parent=base['Normal'],
            fontName='Helvetica',
            fontSize=11,
            textColor=colors.grey,
            alignment=TA_CENTER,
            spaceAfter=4,
        ),
        'section_head': ParagraphStyle(
            'SectionHead',
            parent=base['Normal'],
            fontName='Helvetica-Bold',
            fontSize=10,
            textColor=primary_color,
            spaceBefore=8,
            spaceAfter=4,
        ),
        'body': ParagraphStyle(
            'Body',
            parent=base['Normal'],
            fontName='Helvetica',
            fontSize=9.5,
            spaceAfter=4,
            leading=14,
        ),
        'footer': ParagraphStyle(
            'Footer',
            parent=base['Normal'],
            fontName='Helvetica',
            fontSize=8,
            textColor=colors.grey,
            alignment=TA_CENTER,
            spaceAfter=3,
        ),
        'license_num': ParagraphStyle(
            'LicenseNum',
            parent=base['Normal'],
            fontName='Courier-Bold',
            fontSize=18,
            textColor=primary_color,
            alignment=TA_CENTER,
            spaceAfter=6,
        ),
        'label': ParagraphStyle(
            'Label',
            parent=base['Normal'],
            fontName='Helvetica-Bold',
            fontSize=9,
            textColor=colors.HexColor('#555555'),
        ),
        'value': ParagraphStyle(
            'Value',
            parent=base['Normal'],
            fontName='Helvetica',
            fontSize=9.5,
        ),
    }
    return styles


def _header_block(ss, story, styles, primary_color, secondary_color, title, subtitle):
    """Add a branded header to the PDF story, including the logo when available."""
    import os
    from django.conf import settings as django_settings

    # ── Logo ──────────────────────────────────────────────────────────────────
    if ss.logo:
        logo_path = os.path.join(django_settings.MEDIA_ROOT, str(ss.logo))
        if os.path.exists(logo_path):
            try:
                from reportlab.platypus import Image as RLImage
                logo_img = RLImage(logo_path, height=18 * mm, kind='proportional')
                story.append(logo_img)
                story.append(Spacer(1, 4 * mm))
            except Exception:
                pass  # Logo load failure is non-fatal — fall through to text

    # Org name (shown whether or not logo is present)
    story.append(Paragraph(ss.site_name.upper(), styles['title']))
    story.append(Paragraph(ss.institution_name or ss.country_name, styles['subtitle']))

    # Color bar
    story.append(HRFlowable(
        width='100%', thickness=4,
        color=primary_color, spaceAfter=10,
    ))
    story.append(HRFlowable(
        width='100%', thickness=2,
        color=secondary_color, spaceAfter=14,
    ))

    # Document title
    story.append(Paragraph(title, styles['title']))
    if subtitle:
        story.append(Paragraph(subtitle, styles['subtitle']))
    story.append(Spacer(1, 8 * mm))


def _info_table(data, primary_color):
    """Build a two-column info table."""
    table = Table(data, colWidths=[55 * mm, 115 * mm])
    table.setStyle(TableStyle([
        ('BACKGROUND',  (0, 0), (0, -1), colors.HexColor('#f5f5f5')),
        ('FONTNAME',    (0, 0), (0, -1), 'Helvetica-Bold'),
        ('FONTNAME',    (1, 0), (1, -1), 'Helvetica'),
        ('FONTSIZE',    (0, 0), (-1, -1), 9.5),
        ('TEXTCOLOR',   (0, 0), (0, -1), colors.HexColor('#444444')),
        ('GRID',        (0, 0), (-1, -1), 0.4, colors.HexColor('#dddddd')),
        ('TOPPADDING',  (0, 0), (-1, -1), 7),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 7),
        ('LEFTPADDING', (0, 0), (-1, -1), 10),
        ('RIGHTPADDING', (0, 0), (-1, -1), 10),
        ('ROWBACKGROUNDS', (0, 0), (-1, -1), [colors.white, colors.HexColor('#fafafa')]),
        ('VALIGN',      (0, 0), (-1, -1), 'MIDDLE'),
    ]))
    return table


# ─── Public API ────────────────────────────────────────────────────────────────

def generate_license_pdf(license_obj):
    """Generate an official license certificate PDF. Returns a BytesIO buffer."""
    ss = _get_settings()
    primary = _hex_to_color(ss.primary_color)
    secondary = _hex_to_color(ss.secondary_color)

    buffer = BytesIO()
    doc = SimpleDocTemplate(
        buffer, pagesize=A4,
        rightMargin=22 * mm, leftMargin=22 * mm,
        topMargin=18 * mm, bottomMargin=18 * mm,
        title=f'License {license_obj.license_number}',
        author=ss.site_name,
    )

    styles = _build_styles(primary, secondary)
    story = []
    app = license_obj.application

    _header_block(
        ss, story, styles, primary, secondary,
        title='ENVIRONMENTAL LICENSE',
        subtitle='Licença Ambiental  |  Lisensa Ambiental',
    )

    # ── License number box ────────────────────────────────────────────────────
    license_num_data = [[Paragraph(
        f'License No.: {license_obj.license_number}',
        styles['license_num'],
    )]]
    ln_table = Table(license_num_data, colWidths=[170 * mm])
    ln_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, -1), colors.HexColor('#e8f5e9')),
        ('BOX',        (0, 0), (-1, -1), 1.5, primary),
        ('TOPPADDING',    (0, 0), (-1, -1), 12),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 12),
        ('LEFTPADDING',   (0, 0), (-1, -1), 14),
        ('RIGHTPADDING',  (0, 0), (-1, -1), 14),
    ]))
    story.append(ln_table)
    story.append(Spacer(1, 8 * mm))

    # ── Project & License details ─────────────────────────────────────────────
    story.append(Paragraph('LICENSE DETAILS', styles['section_head']))
    holder = app.company_name or app.applicant.get_full_name() or app.applicant.username
    data = [
        ['License Holder', holder],
        ['Project Name', app.project_name],
        ['License Type', app.license_type.name],
        ['Project Location', app.project_location],
        ['Municipality', app.municipality.name if app.municipality else '—'],
        ['Admin. Post', app.administrative_post.name if app.administrative_post else '—'],
        ['Suku / Village', app.suku.name if app.suku else '—'],
        ['Application No.', app.application_number],
        ['Issue Date', license_obj.issued_date.strftime('%d %B %Y')],
        ['Expiry Date', license_obj.expiry_date.strftime('%d %B %Y')],
        ['Issued By', license_obj.issued_by.get_full_name_or_username()],
    ]
    story.append(_info_table(data, primary))
    story.append(Spacer(1, 6 * mm))

    # ── Conditions ────────────────────────────────────────────────────────────
    if license_obj.conditions:
        story.append(KeepTogether([
            Paragraph('LICENSE CONDITIONS', styles['section_head']),
            HRFlowable(width='100%', thickness=0.5, color=colors.lightgrey, spaceAfter=6),
            Paragraph(license_obj.conditions.replace('\n', '<br/>'), styles['body']),
            Spacer(1, 6 * mm),
        ]))

    # ── Signature area ────────────────────────────────────────────────────────
    story.append(Spacer(1, 10 * mm))
    sig_data = [
        [
            Paragraph('____________________________', styles['body']),
            Paragraph('____________________________', styles['body']),
        ],
        [
            Paragraph('Authorized Signature', styles['footer']),
            Paragraph('Official Stamp', styles['footer']),
        ],
        [
            Paragraph(f'{ss.site_name}', styles['footer']),
            Paragraph(f'Date: {license_obj.issued_date.strftime("%d/%m/%Y")}', styles['footer']),
        ],
    ]
    sig_table = Table(sig_data, colWidths=[85 * mm, 85 * mm])
    sig_table.setStyle(TableStyle([
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('TOPPADDING', (0, 0), (-1, -1), 6),
    ]))
    story.append(sig_table)

    # ── Footer ────────────────────────────────────────────────────────────────
    story.append(Spacer(1, 8 * mm))
    story.append(HRFlowable(width='100%', thickness=0.5, color=colors.lightgrey, spaceAfter=6))
    story.append(Paragraph(ss.license_footer_text, styles['footer']))
    if ss.license_verify_url:
        story.append(Paragraph(
            f'Verify this license at: {ss.license_verify_url}',
            styles['footer'],
        ))
    story.append(Paragraph(
        f'{ss.site_name} | {ss.contact_email} | {ss.contact_phone}',
        styles['footer'],
    ))

    doc.build(story)
    buffer.seek(0)
    return buffer


def generate_application_pdf(application):
    """Generate an application summary PDF. Returns a BytesIO buffer."""
    ss = _get_settings()
    primary = _hex_to_color(ss.primary_color)
    secondary = _hex_to_color(ss.secondary_color)

    buffer = BytesIO()
    doc = SimpleDocTemplate(
        buffer, pagesize=A4,
        rightMargin=22 * mm, leftMargin=22 * mm,
        topMargin=18 * mm, bottomMargin=18 * mm,
        title=f'Application {application.application_number}',
        author=ss.site_name,
    )

    styles = _build_styles(primary, secondary)
    story = []

    _header_block(
        ss, story, styles, primary, secondary,
        title='LICENSE APPLICATION SUMMARY',
        subtitle=f'{application.application_number}  |  {application.get_status_display()}',
    )

    # ── Application details ───────────────────────────────────────────────────
    story.append(Paragraph('APPLICATION INFORMATION', styles['section_head']))
    data = [
        ['Application No.', application.application_number],
        ['Status', application.get_status_display()],
        ['License Type', f'{application.license_type.code} – {application.license_type.name}'],
        ['Risk Level', application.license_type.get_risk_level_display()],
        ['Application Fee', f'USD {application.license_type.fee_amount}'],
        ['Created', application.created_at.strftime('%d %B %Y')],
        ['Submitted', application.submitted_at.strftime('%d %B %Y') if application.submitted_at else '—'],
    ]
    story.append(_info_table(data, primary))
    story.append(Spacer(1, 5 * mm))

    # ── Project details ───────────────────────────────────────────────────────
    story.append(Paragraph('PROJECT INFORMATION', styles['section_head']))
    proj_data = [
        ['Project Name', application.project_name],
        ['Municipality', application.municipality.name if application.municipality else '—'],
        ['Admin. Post', application.administrative_post.name if application.administrative_post else '—'],
        ['Suku / Village', application.suku.name if application.suku else '—'],
        ['Location', application.project_location],
        ['Area (ha)', str(application.project_area_hectares) if application.project_area_hectares else '—'],
        ['Investment (USD)', str(application.estimated_investment_usd) if application.estimated_investment_usd else '—'],
        ['Expected Workers', str(application.expected_workers) if application.expected_workers else '—'],
    ]
    story.append(_info_table(proj_data, primary))
    story.append(Spacer(1, 5 * mm))

    if application.project_description:
        story.append(Paragraph('PROJECT DESCRIPTION', styles['section_head']))
        story.append(Paragraph(application.project_description.replace('\n', '<br/>'), styles['body']))
        story.append(Spacer(1, 5 * mm))

    # ── Applicant / Contact ───────────────────────────────────────────────────
    story.append(Paragraph('CONTACT INFORMATION', styles['section_head']))
    contact_data = [
        ['Contact Person', application.contact_person],
        ['Email', application.contact_email],
        ['Phone', application.contact_phone],
        ['Company', application.company_name or '—'],
        ['Registration No.', application.company_registration_no or '—'],
    ]
    story.append(_info_table(contact_data, primary))
    story.append(Spacer(1, 5 * mm))

    # ── Documents ─────────────────────────────────────────────────────────────
    docs = application.documents.all()
    if docs.exists():
        story.append(Paragraph('UPLOADED DOCUMENTS', styles['section_head']))
        doc_data = [['#', 'Document Type', 'Title', 'Uploaded']]
        for i, d in enumerate(docs, 1):
            doc_data.append([
                str(i),
                d.get_document_type_display(),
                d.title,
                d.uploaded_at.strftime('%d %b %Y'),
            ])
        doc_table = Table(doc_data, colWidths=[8 * mm, 48 * mm, 76 * mm, 30 * mm])
        doc_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), primary),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 8.5),
            ('GRID', (0, 0), (-1, -1), 0.4, colors.HexColor('#dddddd')),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#fafafa')]),
            ('TOPPADDING', (0, 0), (-1, -1), 6),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
            ('LEFTPADDING', (0, 0), (-1, -1), 8),
            ('RIGHTPADDING', (0, 0), (-1, -1), 8),
        ]))
        story.append(doc_table)
        story.append(Spacer(1, 5 * mm))

    # ── Environmental ─────────────────────────────────────────────────────────
    if application.environmental_impact_summary or application.mitigation_measures:
        story.append(Paragraph('ENVIRONMENTAL INFORMATION', styles['section_head']))
        if application.environmental_impact_summary:
            story.append(Paragraph('<b>Impact Summary:</b>', styles['body']))
            story.append(Paragraph(
                application.environmental_impact_summary.replace('\n', '<br/>'),
                styles['body'],
            ))
        if application.mitigation_measures:
            story.append(Paragraph('<b>Mitigation Measures:</b>', styles['body']))
            story.append(Paragraph(
                application.mitigation_measures.replace('\n', '<br/>'),
                styles['body'],
            ))
        story.append(Spacer(1, 5 * mm))

    # ── Footer ────────────────────────────────────────────────────────────────
    story.append(HRFlowable(width='100%', thickness=0.5, color=colors.lightgrey, spaceAfter=6))
    story.append(Paragraph(
        f'Generated by {ss.site_name} | {ss.contact_email}',
        styles['footer'],
    ))

    doc.build(story)
    buffer.seek(0)
    return buffer
