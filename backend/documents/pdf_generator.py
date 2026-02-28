"""PDF certificate generator using ReportLab."""
import os
from io import BytesIO
from django.conf import settings
from django.core.files.base import ContentFile
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import cm
from reportlab.lib.colors import HexColor
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER


def generate_certificate_pdf(certificate):
    """Generate a PDF for a given certificate object."""
    student = certificate.student
    profile = getattr(student, "student_profile", None)

    buffer = BytesIO()
    doc = SimpleDocTemplate(
        buffer, pagesize=A4,
        topMargin=3 * cm, bottomMargin=3 * cm,
        leftMargin=2.5 * cm, rightMargin=2.5 * cm,
    )

    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        "CertTitle", parent=styles["Title"],
        fontSize=24, spaceAfter=30,
        textColor=HexColor("#1D4ED8"),
        alignment=TA_CENTER,
    )
    body_style = ParagraphStyle(
        "CertBody", parent=styles["Normal"],
        fontSize=12, leading=18,
        alignment=TA_CENTER,
    )
    label_style = ParagraphStyle(
        "CertLabel", parent=styles["Normal"],
        fontSize=10, textColor=HexColor("#64748B"),
        alignment=TA_CENTER,
    )

    elements = []

    # University header
    elements.append(Paragraph("CENTRAL ASIAN UNIVERSITY", title_style))
    elements.append(Paragraph("Office of the Registrar", label_style))
    elements.append(Spacer(1, 40))

    # Certificate type
    cert_title = certificate.get_cert_type_display().upper()
    elements.append(Paragraph(cert_title, ParagraphStyle(
        "SubTitle", parent=styles["Title"],
        fontSize=18, spaceAfter=20,
        alignment=TA_CENTER,
    )))
    elements.append(Spacer(1, 20))

    # Body text
    body_text = _get_certificate_body(certificate, student, profile)
    elements.append(Paragraph(body_text, body_style))
    elements.append(Spacer(1, 40))

    # Student details table
    if profile:
        data = [
            ["Student Name:", student.get_full_name()],
            ["Student ID:", profile.student_id],
            ["Department:", profile.department],
            ["Year:", str(profile.year)],
        ]
        if certificate.cert_type == "transcript" and profile.gpa:
            data.append(["Current GPA:", str(profile.gpa)])

        table = Table(data, colWidths=[5 * cm, 10 * cm])
        table.setStyle(TableStyle([
            ("FONTSIZE", (0, 0), (-1, -1), 11),
            ("TEXTCOLOR", (0, 0), (0, -1), HexColor("#64748B")),
            ("FONTNAME", (1, 0), (1, -1), "Helvetica-Bold"),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 8),
        ]))
        elements.append(table)

    elements.append(Spacer(1, 60))

    # Signature line
    elements.append(Paragraph("_" * 40, ParagraphStyle("Sig", alignment=TA_CENTER, fontSize=12)))
    elements.append(Paragraph("Authorized Signature", label_style))

    doc.build(elements)

    # Save to certificate
    pdf_content = buffer.getvalue()
    filename = f"{certificate.cert_type}_{student.id}_{certificate.id}.pdf"
    certificate.file.save(filename, ContentFile(pdf_content), save=False)
    certificate.file_size = len(pdf_content)
    buffer.close()


def _get_certificate_body(certificate, student, profile):
    """Generate body text based on certificate type."""
    name = student.get_full_name()
    dept = profile.department if profile else "N/A"

    templates = {
        "admission": f"This is to certify that <b>{name}</b> has been officially admitted to the {dept} program at Central Asian University.",
        "study": f"This is to certify that <b>{name}</b> is currently enrolled as a full-time student in the {dept} department at Central Asian University.",
        "embassy": f"To Whom It May Concern:<br/><br/>This letter certifies that <b>{name}</b> is a bona fide student at Central Asian University, enrolled in the {dept} program. This certificate is issued for visa/embassy purposes.",
        "military": f"This is to certify that <b>{name}</b> is a full-time student at Central Asian University, {dept} department. This certificate is issued for military office registration purposes.",
        "transcript": f"The following is the official academic transcript for <b>{name}</b>, {dept} department.",
        "deans_list": f"This is to certify that <b>{name}</b> has been placed on the Dean's List for outstanding academic achievement in the {dept} program.",
    }
    return templates.get(certificate.cert_type, f"Certificate issued for {name}.")
