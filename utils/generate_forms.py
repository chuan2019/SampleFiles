"""
Generate realistic filled insurance application forms and questionnaires as PDFs.
Requires: pip install reportlab faker

Includes synthetic ACORD-style forms for Document AI testing:
    - ACORD 125 (Commercial Insurance Application)
    - ACORD 126 (Commercial General Liability Section)
    - ACORD 140 (Property Section)

These are non-official, fake filled samples for development/testing only.
"""

import argparse
import random
from datetime import date, timedelta
from pathlib import Path

from faker import Faker
from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.platypus import (
    HRFlowable,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)

fake = Faker()
OUTPUT_DIR = Path(__file__).parent.parent / "pdf" / "insurance"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

styles = getSampleStyleSheet()

TITLE_STYLE = ParagraphStyle(
    "FormTitle",
    parent=styles["Heading1"],
    fontSize=14,
    spaceAfter=4,
    spaceBefore=0,
    textColor=colors.HexColor("#1a3a5c"),
    alignment=1,
)
SUBTITLE_STYLE = ParagraphStyle(
    "FormSubtitle",
    parent=styles["Normal"],
    fontSize=10,
    spaceAfter=12,
    textColor=colors.HexColor("#1a3a5c"),
    alignment=1,
)
SECTION_STYLE = ParagraphStyle(
    "SectionHeader",
    parent=styles["Heading2"],
    fontSize=11,
    spaceAfter=4,
    spaceBefore=10,
    textColor=colors.white,
    backColor=colors.HexColor("#1a3a5c"),
    leftIndent=-6,
    rightIndent=-6,
    borderPadding=(3, 6, 3, 6),
)
LABEL_STYLE = ParagraphStyle(
    "FieldLabel",
    parent=styles["Normal"],
    fontSize=8,
    textColor=colors.HexColor("#555555"),
    spaceAfter=0,
)
VALUE_STYLE = ParagraphStyle(
    "FieldValue",
    parent=styles["Normal"],
    fontSize=10,
    spaceAfter=2,
    fontName="Helvetica",
)
SMALL_STYLE = ParagraphStyle(
    "SmallPrint",
    parent=styles["Normal"],
    fontSize=7,
    textColor=colors.grey,
)
BODY_STYLE = ParagraphStyle(
    "Body",
    parent=styles["Normal"],
    fontSize=9,
    spaceAfter=4,
)


def underline_table(label, value, label_width=2.2 * inch, value_width=4.0 * inch):
    """Single labeled field rendered as a two-column table row."""
    data = [
        [Paragraph(label, LABEL_STYLE), Paragraph(str(value), VALUE_STYLE)],
        ["", HRFlowable(width="100%", thickness=0.5, color=colors.grey)],
    ]
    t = Table(data, colWidths=[label_width, value_width])
    t.setStyle(
        TableStyle(
            [
                ("VALIGN", (0, 0), (-1, -1), "BOTTOM"),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 1),
                ("TOPPADDING", (0, 0), (-1, -1), 1),
            ]
        )
    )
    return t


def two_col_fields(fields):
    """Render a list of (label, value) pairs in two columns."""
    rows = []
    for i in range(0, len(fields), 2):
        left = fields[i]
        right = fields[i + 1] if i + 1 < len(fields) else ("", "")
        row_data = [
            [Paragraph(left[0], LABEL_STYLE), Paragraph(right[0], LABEL_STYLE)],
            [
                Paragraph(str(left[1]), VALUE_STYLE),
                Paragraph(str(right[1]), VALUE_STYLE),
            ],
            [
                HRFlowable(width="100%", thickness=0.5, color=colors.grey),
                HRFlowable(width="100%", thickness=0.5, color=colors.grey),
            ],
        ]
        t = Table(row_data, colWidths=[3.0 * inch, 3.2 * inch])
        t.setStyle(
            TableStyle(
                [
                    ("VALIGN", (0, 0), (-1, -1), "BOTTOM"),
                    ("BOTTOMPADDING", (0, 0), (-1, -1), 1),
                    ("TOPPADDING", (0, 0), (-1, -1), 1),
                    ("LEFTPADDING", (0, 0), (-1, -1), 0),
                    ("RIGHTPADDING", (0, 0), (-1, -1), 6),
                ]
            )
        )
        rows.append(t)
    return rows


def checkbox_row(items, checked):
    """Render a row of labeled checkboxes. checked is a set of true item names."""
    cells = []
    for label in items:
        mark = "[X]" if label in checked else "[ ]"
        cells.append(Paragraph(f"{mark}  {label}", BODY_STYLE))
    t = Table([cells], colWidths=[6.2 * inch / len(items)] * len(items))
    t.setStyle(TableStyle([("LEFTPADDING", (0, 0), (-1, -1), 0)]))
    return t


def yn(value):
    return "Yes" if value else "No"


def random_date(start_years_ago=10, end_years_ago=0):
    start = date.today() - timedelta(days=start_years_ago * 365)
    end = date.today() - timedelta(days=end_years_ago * 365)
    delta = (end - start).days
    return start + timedelta(days=random.randint(0, delta))


# ---------------------------------------------------------------------------
# Form 1: Cyber / Ransomware Supplemental Application
# ---------------------------------------------------------------------------

def generate_cyber_application(index=0):
    company = fake.company()
    naics = random.choice(["5112", "5415", "5182", "6211", "5241", "4541", "3674"])
    revenue = random.choice([
        "$2.5M", "$8.1M", "$14.3M", "$22.0M", "$47.8M", "$103.4M", "$215.0M"
    ])
    employees = random.randint(15, 2500)
    policy_start = random_date(0, 0) + timedelta(days=random.randint(1, 90))
    policy_end = policy_start + timedelta(days=365)
    limit = random.choice(["$500,000", "$1,000,000", "$2,000,000", "$5,000,000"])
    retention = random.choice(["$10,000", "$25,000", "$50,000", "$100,000"])
    contact = fake.name()
    title = random.choice(["CTO", "CISO", "IT Director", "CFO", "VP of Operations"])

    has_mfa = random.random() > 0.25
    has_edr = random.random() > 0.3
    has_backup = random.random() > 0.15
    backup_offsite = has_backup and random.random() > 0.2
    backup_tested = has_backup and random.random() > 0.25
    has_patch = random.random() > 0.2
    has_ir_plan = random.random() > 0.35
    has_security_training = random.random() > 0.3
    has_email_filter = random.random() > 0.2
    has_vuln_scan = random.random() > 0.4
    prior_incident = random.random() > 0.75
    prior_loss_amount = f"${random.randint(5, 250) * 1000:,}" if prior_incident else "N/A"

    cloud_providers = random.sample(["AWS", "Azure", "Google Cloud", "Oracle Cloud"], k=random.randint(1, 3))
    critical_systems = random.sample(
        ["EHR/EMR", "ERP", "CRM", "SCADA/ICS", "Payment Processing", "Email", "File Servers"],
        k=random.randint(2, 5),
    )

    filename = OUTPUT_DIR / f"cyber-ransomware-app-{index:02d}.pdf"
    doc = SimpleDocTemplate(
        str(filename),
        pagesize=letter,
        leftMargin=0.85 * inch,
        rightMargin=0.85 * inch,
        topMargin=0.75 * inch,
        bottomMargin=0.75 * inch,
    )

    story = []

    # Header
    story.append(Paragraph("ACME INSURANCE GROUP", TITLE_STYLE))
    story.append(Paragraph("Cyber Liability & Ransomware Supplemental Application", SUBTITLE_STYLE))
    story.append(Paragraph(
        f"Policy Period: {policy_start.strftime('%m/%d/%Y')} – {policy_end.strftime('%m/%d/%Y')}  |  "
        f"Requested Limit: {limit}  |  Retention: {retention}",
        SUBTITLE_STYLE,
    ))
    story.append(HRFlowable(width="100%", thickness=1.5, color=colors.HexColor("#1a3a5c")))
    story.append(Spacer(1, 0.1 * inch))

    # Section 1: Applicant Information
    story.append(Paragraph("SECTION 1 — APPLICANT INFORMATION", SECTION_STYLE))
    story.append(Spacer(1, 0.05 * inch))
    for t in two_col_fields([
        ("Named Insured / Organization", company),
        ("NAICS Code", naics),
        ("Mailing Address", fake.street_address()),
        ("City, State, ZIP", f"{fake.city()}, {fake.state_abbr()} {fake.zipcode()}"),
        ("Website", f"www.{company.lower().replace(' ', '').replace(',', '').replace('.', '')[:18]}.com"),
        ("Annual Revenue", revenue),
        ("Number of Employees", str(employees)),
        ("Primary Contact", contact),
        ("Title", title),
        ("Phone", fake.phone_number()),
        ("Email", fake.company_email()),
        ("Industry / Description of Operations",
         random.choice(["Healthcare provider", "Financial services", "Technology SaaS", "Manufacturing",
                        "Retail e-commerce", "Legal services", "Education", "Government contractor"])),
    ]):
        story.append(t)
        story.append(Spacer(1, 0.04 * inch))

    # Section 2: IT Infrastructure
    story.append(Spacer(1, 0.05 * inch))
    story.append(Paragraph("SECTION 2 — IT INFRASTRUCTURE & SECURITY CONTROLS", SECTION_STYLE))
    story.append(Spacer(1, 0.05 * inch))

    story.append(Paragraph("2.1  Does the organization use cloud services?  " + yn(True), BODY_STYLE))
    story.append(Paragraph(f"     Cloud Providers: {', '.join(cloud_providers)}", BODY_STYLE))
    story.append(Paragraph(f"2.2  Critical systems / applications: {', '.join(critical_systems)}", BODY_STYLE))
    story.append(Paragraph(
        f"2.3  Number of endpoints (desktops/laptops/servers): {random.randint(20, employees)}", BODY_STYLE
    ))
    story.append(Paragraph(
        f"2.4  Percentage of workforce remote / hybrid: {random.choice([0, 10, 25, 40, 60, 75, 100])}%",
        BODY_STYLE,
    ))

    story.append(Spacer(1, 0.08 * inch))
    story.append(Paragraph("Security Controls — check all that apply:", LABEL_STYLE))
    story.append(Spacer(1, 0.03 * inch))

    controls = {
        "Multi-Factor Authentication (MFA) — all remote access": has_mfa,
        "MFA — privileged / admin accounts": has_mfa and random.random() > 0.2,
        "Endpoint Detection & Response (EDR/XDR)": has_edr,
        "Email filtering / anti-phishing": has_email_filter,
        "Vulnerability scanning (quarterly or more frequent)": has_vuln_scan,
        "Patch management program": has_patch,
        "Network segmentation": random.random() > 0.45,
        "Web application firewall (WAF)": random.random() > 0.5,
        "Privileged Access Management (PAM)": random.random() > 0.55,
        "Security awareness training (annual or more frequent)": has_security_training,
        "Incident response plan (documented & tested)": has_ir_plan,
        "Cyber insurance broker / risk advisor engaged": random.random() > 0.4,
    }
    checked = {k for k, v in controls.items() if v}
    for ctrl in controls:
        mark = "[X]" if ctrl in checked else "[ ]"
        story.append(Paragraph(f"   {mark}  {ctrl}", BODY_STYLE))

    # Section 3: Backup & Recovery
    story.append(Spacer(1, 0.05 * inch))
    story.append(Paragraph("SECTION 3 — BACKUP & DISASTER RECOVERY", SECTION_STYLE))
    story.append(Spacer(1, 0.05 * inch))

    for t in two_col_fields([
        ("Backups performed for critical data?", yn(has_backup)),
        ("Backup frequency", random.choice(["Daily", "Weekly", "Real-time", "Twice daily"]) if has_backup else "N/A"),
        ("Backups stored offsite / air-gapped?", yn(backup_offsite)),
        ("Backups tested for restoration (at least annually)?", yn(backup_tested)),
        ("RTO (Recovery Time Objective)", random.choice(["4 hrs", "8 hrs", "24 hrs", "72 hrs", "Unknown"]) if has_backup else "N/A"),
        ("RPO (Recovery Point Objective)", random.choice(["1 hr", "4 hrs", "24 hrs", "48 hrs", "Unknown"]) if has_backup else "N/A"),
    ]):
        story.append(t)
        story.append(Spacer(1, 0.04 * inch))

    # Section 4: Prior Claims
    story.append(Spacer(1, 0.05 * inch))
    story.append(Paragraph("SECTION 4 — PRIOR INCIDENTS & CLAIMS HISTORY", SECTION_STYLE))
    story.append(Spacer(1, 0.05 * inch))

    story.append(Paragraph(
        f"4.1  Has the organization experienced a ransomware attack or data breach in the past 5 years?  {yn(prior_incident)}",
        BODY_STYLE,
    ))
    if prior_incident:
        story.append(Paragraph(
            f"     Date of incident: {random_date(5, 1).strftime('%m/%d/%Y')}     "
            f"Estimated loss: {prior_loss_amount}     "
            f"Claim filed with prior insurer: {yn(random.random() > 0.3)}",
            BODY_STYLE,
        ))
    story.append(Paragraph(
        "4.2  Are you aware of any circumstances that may give rise to a claim?  " + yn(False),
        BODY_STYLE,
    ))

    # Section 5: Signature
    story.append(Spacer(1, 0.1 * inch))
    story.append(Paragraph("SECTION 5 — ATTESTATION & SIGNATURE", SECTION_STYLE))
    story.append(Spacer(1, 0.05 * inch))
    story.append(Paragraph(
        "The undersigned authorized representative of the applicant declares that the statements set forth "
        "herein are true, complete, and accurate to the best of their knowledge and belief. The undersigned "
        "agrees that this application shall be the basis of the contract if a policy is issued.",
        BODY_STYLE,
    ))
    story.append(Spacer(1, 0.1 * inch))

    sig_date = random_date(0, 0)
    for t in two_col_fields([
        ("Signature of Authorized Representative", ""),
        ("Date", sig_date.strftime("%m/%d/%Y")),
        ("Printed Name", contact),
        ("Title", title),
    ]):
        story.append(t)
        story.append(Spacer(1, 0.06 * inch))

    story.append(Spacer(1, 0.1 * inch))
    story.append(Paragraph(
        "FOR INTERNAL USE ONLY — Underwriter: ____________   Risk Score: ____   Decision: ☐ Bind  ☐ Refer  ☐ Decline",
        SMALL_STYLE,
    ))

    doc.build(story)
    return filename


# ---------------------------------------------------------------------------
# Form 2: Commercial General Liability Application
# ---------------------------------------------------------------------------

def generate_cgl_application(index=0):
    company = fake.company()
    contact = fake.name()
    est_year = random.randint(1985, 2020)
    revenue = random.choice(["$850K", "$1.2M", "$3.7M", "$9.5M", "$18.2M", "$42.0M"])
    employees_ft = random.randint(3, 500)
    employees_pt = random.randint(0, employees_ft // 2)
    subcontractors = random.randint(0, 20)
    premises = random.randint(1, 5)
    sq_ft = random.randint(1000, 50000)
    policy_start = date.today() + timedelta(days=random.randint(1, 60))
    occ_limit = random.choice(["$500,000", "$1,000,000", "$2,000,000"])
    agg_limit = random.choice(["$1,000,000", "$2,000,000", "$4,000,000"])

    operations = random.choice([
        "General contracting — residential remodeling",
        "Janitorial & commercial cleaning services",
        "Landscaping & lawn maintenance",
        "IT consulting & managed services",
        "Retail — sporting goods",
        "Restaurant & food service",
        "Electrical contractor",
        "HVAC installation & repair",
        "Plumbing services",
        "Event planning & management",
    ])

    filename = OUTPUT_DIR / f"cgl-application-{index:02d}.pdf"
    doc = SimpleDocTemplate(
        str(filename),
        pagesize=letter,
        leftMargin=0.85 * inch,
        rightMargin=0.85 * inch,
        topMargin=0.75 * inch,
        bottomMargin=0.75 * inch,
    )
    story = []

    story.append(Paragraph("ACME INSURANCE GROUP", TITLE_STYLE))
    story.append(Paragraph("Commercial General Liability — Application for Insurance", SUBTITLE_STYLE))
    story.append(HRFlowable(width="100%", thickness=1.5, color=colors.HexColor("#1a3a5c")))
    story.append(Spacer(1, 0.1 * inch))

    story.append(Paragraph("SECTION 1 — NAMED INSURED & CONTACT", SECTION_STYLE))
    story.append(Spacer(1, 0.05 * inch))
    for t in two_col_fields([
        ("Named Insured", company),
        ("Year Business Established", str(est_year)),
        ("DBA / Trade Name", ""),
        ("Entity Type", random.choice(["Corporation", "LLC", "Sole Proprietor", "Partnership", "Non-Profit"])),
        ("Mailing Address", fake.street_address()),
        ("City, State, ZIP", f"{fake.city()}, {fake.state_abbr()} {fake.zipcode()}"),
        ("Primary Contact", contact),
        ("Phone", fake.phone_number()),
        ("Email", fake.company_email()),
        ("FEIN / Tax ID", f"{random.randint(10,99)}-{random.randint(1000000,9999999)}"),
        ("Website", f"www.{fake.domain_name()}"),
        ("SIC Code", str(random.randint(1500, 9000))),
    ]):
        story.append(t)
        story.append(Spacer(1, 0.04 * inch))

    story.append(Spacer(1, 0.05 * inch))
    story.append(Paragraph("SECTION 2 — DESCRIPTION OF OPERATIONS", SECTION_STYLE))
    story.append(Spacer(1, 0.05 * inch))
    story.append(underline_table("Describe all operations / products / services:", operations, 2.8 * inch, 3.4 * inch))
    story.append(Spacer(1, 0.04 * inch))
    for t in two_col_fields([
        ("Annual Gross Revenue", revenue),
        ("Effective Date Requested", policy_start.strftime("%m/%d/%Y")),
        ("Full-Time Employees", str(employees_ft)),
        ("Part-Time Employees", str(employees_pt)),
        ("Subcontractors used?", yn(subcontractors > 0)),
        ("# of Subcontractors", str(subcontractors) if subcontractors else "N/A"),
        ("Number of Premises / Locations", str(premises)),
        ("Total Square Footage (all locations)", f"{sq_ft:,} sq ft"),
    ]):
        story.append(t)
        story.append(Spacer(1, 0.04 * inch))

    story.append(Spacer(1, 0.05 * inch))
    story.append(Paragraph("SECTION 3 — COVERAGE REQUESTED", SECTION_STYLE))
    story.append(Spacer(1, 0.05 * inch))

    coverage_data = [
        ["Coverage", "Each Occurrence / Limit", "Deductible", "Requested"],
        ["Commercial General Liability", occ_limit, "$1,000", "[X]"],
        ["Products & Completed Operations", occ_limit, "$1,000", "[X]" if random.random() > 0.2 else "[ ]"],
        ["Personal & Advertising Injury", occ_limit, "$0", "[X]"],
        ["General Aggregate", agg_limit, "N/A", "[X]"],
        ["Medical Payments", "$5,000 / person", "$0", "[X]" if random.random() > 0.3 else "[ ]"],
        ["Hired & Non-Owned Auto", "$1,000,000", "$1,000", "[X]" if random.random() > 0.4 else "[ ]"],
        ["Umbrella / Excess (if requested)", random.choice(["$1,000,000", "$5,000,000", "N/A"]), "$0", "[ ]" if random.random() > 0.4 else "[X]"],
    ]
    cov_table = Table(coverage_data, colWidths=[2.8 * inch, 1.6 * inch, 1.0 * inch, 0.8 * inch])
    cov_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1a3a5c")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("FONTSIZE", (0, 0), (-1, -1), 9),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#f0f4f8")]),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("LEFTPADDING", (0, 0), (-1, -1), 4),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
        ("TOPPADDING", (0, 0), (-1, -1), 4),
    ]))
    story.append(cov_table)

    story.append(Spacer(1, 0.05 * inch))
    story.append(Paragraph("SECTION 4 — LOSS HISTORY (past 5 years)", SECTION_STYLE))
    story.append(Spacer(1, 0.05 * inch))

    has_losses = random.random() > 0.65
    story.append(Paragraph(
        f"4.1  Any losses, claims, or suits in the past 5 years?  {yn(has_losses)}", BODY_STYLE
    ))
    if has_losses:
        loss_table_data = [["Date", "Type of Loss", "Amount Paid", "Amount Reserved", "Status"]]
        for _ in range(random.randint(1, 3)):
            loss_table_data.append([
                random_date(5, 0).strftime("%m/%d/%Y"),
                random.choice(["Bodily Injury", "Property Damage", "Products Liability", "Slip & Fall"]),
                f"${random.randint(0, 150) * 1000:,}",
                f"${random.randint(0, 50) * 1000:,}",
                random.choice(["Closed", "Open", "Closed - No Payment"]),
            ])
        lt = Table(loss_table_data, colWidths=[1.0 * inch, 1.8 * inch, 1.1 * inch, 1.1 * inch, 1.2 * inch])
        lt.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#e8edf3")),
            ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
            ("FONTSIZE", (0, 0), (-1, -1), 8),
            ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
            ("LEFTPADDING", (0, 0), (-1, -1), 4),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
        ]))
        story.append(lt)
    else:
        story.append(Paragraph("     No losses to report.", BODY_STYLE))

    story.append(Spacer(1, 0.05 * inch))
    story.append(Paragraph("SECTION 5 — ATTESTATION", SECTION_STYLE))
    story.append(Spacer(1, 0.05 * inch))
    story.append(Paragraph(
        "I/We declare that the information in this application is true and complete. "
        "I/We understand that any material misrepresentation may render any policy issued null and void.",
        BODY_STYLE,
    ))
    story.append(Spacer(1, 0.1 * inch))
    for t in two_col_fields([
        ("Signature", ""),
        ("Date", date.today().strftime("%m/%d/%Y")),
        ("Printed Name", contact),
        ("Title", random.choice(["Owner", "President", "CEO", "CFO", "Office Manager"])),
    ]):
        story.append(t)
        story.append(Spacer(1, 0.06 * inch))

    doc.build(story)
    return filename


# ---------------------------------------------------------------------------
# Form 3: Health Insurance Enrollment / Questionnaire
# ---------------------------------------------------------------------------

def generate_health_enrollment(index=0):
    first = fake.first_name()
    last = fake.last_name()
    dob = fake.date_of_birth(minimum_age=22, maximum_age=70)
    gender = random.choice(["Male", "Female"])
    ssn_last4 = f"XXX-XX-{random.randint(1000, 9999)}"
    employer = fake.company()
    hire_date = random_date(10, 0)
    plan = random.choice(["Gold PPO", "Silver HMO", "Bronze HDHP", "Platinum EPO"])
    effective = date.today().replace(day=1) + timedelta(days=32)
    effective = effective.replace(day=1)

    spouse = random.random() > 0.45
    children_count = random.randint(0, 3) if random.random() > 0.4 else 0
    dependents = []
    if spouse:
        dependents.append({
            "Name": f"{fake.first_name()} {last}",
            "Relationship": "Spouse",
            "DOB": fake.date_of_birth(minimum_age=22, maximum_age=70).strftime("%m/%d/%Y"),
            "SSN (last 4)": f"XXX-XX-{random.randint(1000, 9999)}",
            "Gender": random.choice(["Male", "Female"]),
        })
    for _ in range(children_count):
        dependents.append({
            "Name": f"{fake.first_name()} {last}",
            "Relationship": "Child",
            "DOB": fake.date_of_birth(minimum_age=0, maximum_age=25).strftime("%m/%d/%Y"),
            "SSN (last 4)": f"XXX-XX-{random.randint(1000, 9999)}",
            "Gender": random.choice(["Male", "Female"]),
        })

    conditions = ["Diabetes", "Hypertension", "Asthma", "Heart Disease", "Cancer (last 5 yrs)",
                  "Depression/Anxiety", "Kidney Disease", "COPD", "Arthritis", "Thyroid Disorder"]
    has_conditions = {c: random.random() > 0.82 for c in conditions}
    current_meds = random.random() > 0.5
    surgeries = random.random() > 0.6
    tobacco = random.random() > 0.8
    primary_care = fake.name()

    filename = OUTPUT_DIR / f"health-enrollment-{index:02d}.pdf"
    doc = SimpleDocTemplate(
        str(filename),
        pagesize=letter,
        leftMargin=0.85 * inch,
        rightMargin=0.85 * inch,
        topMargin=0.75 * inch,
        bottomMargin=0.75 * inch,
    )
    story = []

    story.append(Paragraph("ACME HEALTH BENEFITS", TITLE_STYLE))
    story.append(Paragraph("Group Health Insurance — Employee Enrollment & Medical Questionnaire", SUBTITLE_STYLE))
    story.append(HRFlowable(width="100%", thickness=1.5, color=colors.HexColor("#1a3a5c")))
    story.append(Spacer(1, 0.1 * inch))

    story.append(Paragraph("SECTION 1 — EMPLOYEE INFORMATION", SECTION_STYLE))
    story.append(Spacer(1, 0.05 * inch))
    for t in two_col_fields([
        ("Last Name", last),
        ("First Name", first),
        ("Date of Birth", dob.strftime("%m/%d/%Y")),
        ("Gender", gender),
        ("SSN (last 4 digits)", ssn_last4),
        ("Marital Status", random.choice(["Single", "Married", "Domestic Partner", "Divorced", "Widowed"])),
        ("Home Address", fake.street_address()),
        ("City, State, ZIP", f"{fake.city()}, {fake.state_abbr()} {fake.zipcode()}"),
        ("Phone (Home)", fake.phone_number()),
        ("Phone (Cell)", fake.phone_number()),
        ("Email Address", fake.email()),
        ("Employer / Group Name", employer),
        ("Employee ID / Badge #", str(random.randint(10000, 99999))),
        ("Department", random.choice(["Engineering", "Sales", "HR", "Finance", "Operations", "Marketing", "Legal"])),
        ("Date of Hire", hire_date.strftime("%m/%d/%Y")),
        ("Requested Effective Date", effective.strftime("%m/%d/%Y")),
    ]):
        story.append(t)
        story.append(Spacer(1, 0.04 * inch))

    story.append(Spacer(1, 0.05 * inch))
    story.append(Paragraph("SECTION 2 — PLAN SELECTION", SECTION_STYLE))
    story.append(Spacer(1, 0.05 * inch))
    plans = ["Gold PPO", "Silver HMO", "Bronze HDHP", "Platinum EPO"]
    plan_marks = {p: ("[X]" if p == plan else "[ ]") for p in plans}
    plan_row = Table(
        [[Paragraph(f"{plan_marks[p]}  {p}", BODY_STYLE) for p in plans]],
        colWidths=[1.55 * inch] * 4,
    )
    story.append(plan_row)
    story.append(Spacer(1, 0.04 * inch))
    coverage_options = ["Employee Only", "Employee + Spouse", "Employee + Child(ren)", "Family"]
    cv = "Family" if spouse and children_count else ("Employee + Spouse" if spouse else ("Employee + Child(ren)" if children_count else "Employee Only"))
    cv_marks = {c: ("[X]" if c == cv else "[ ]") for c in coverage_options}
    cv_row = Table(
        [[Paragraph(f"{cv_marks[c]}  {c}", BODY_STYLE) for c in coverage_options]],
        colWidths=[1.55 * inch] * 4,
    )
    story.append(Paragraph("Coverage Tier:", LABEL_STYLE))
    story.append(cv_row)

    story.append(Spacer(1, 0.05 * inch))
    story.append(Paragraph("SECTION 3 — DEPENDENTS", SECTION_STYLE))
    story.append(Spacer(1, 0.05 * inch))
    if dependents:
        dep_data = [["Name", "Relationship", "Date of Birth", "Gender", "SSN (last 4)"]]
        for d in dependents:
            dep_data.append([d["Name"], d["Relationship"], d["DOB"], d["Gender"], d["SSN (last 4)"]])
        dep_table = Table(dep_data, colWidths=[1.8 * inch, 1.0 * inch, 1.1 * inch, 0.7 * inch, 1.6 * inch])
        dep_table.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1a3a5c")),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
            ("FONTSIZE", (0, 0), (-1, -1), 9),
            ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#f0f4f8")]),
            ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
            ("LEFTPADDING", (0, 0), (-1, -1), 4),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
        ]))
        story.append(dep_table)
    else:
        story.append(Paragraph("No dependents to enroll.", BODY_STYLE))

    story.append(Spacer(1, 0.05 * inch))
    story.append(Paragraph("SECTION 4 — MEDICAL HISTORY QUESTIONNAIRE", SECTION_STYLE))
    story.append(Spacer(1, 0.05 * inch))
    story.append(Paragraph(
        "Please indicate whether you or any enrolled dependent have been diagnosed with or treated for "
        "any of the following conditions in the past 10 years:", BODY_STYLE
    ))
    story.append(Spacer(1, 0.04 * inch))

    cond_pairs = list(conditions)
    for i in range(0, len(cond_pairs), 2):
        left = cond_pairs[i]
        right = cond_pairs[i + 1] if i + 1 < len(cond_pairs) else None
        left_mark = "[X]" if has_conditions[left] else "[ ]"
        if right:
            right_mark = "[X]" if has_conditions[right] else "[ ]"
            row = Table(
                [[Paragraph(f"{left_mark}  {left}", BODY_STYLE), Paragraph(f"{right_mark}  {right}", BODY_STYLE)]],
                colWidths=[3.1 * inch, 3.1 * inch],
            )
        else:
            row = Table(
                [[Paragraph(f"{left_mark}  {left}", BODY_STYLE), Paragraph("", BODY_STYLE)]],
                colWidths=[3.1 * inch, 3.1 * inch],
            )
        story.append(row)

    story.append(Spacer(1, 0.06 * inch))
    for t in two_col_fields([
        ("Currently taking prescription medications?", yn(current_meds)),
        ("If Yes, list medications:", fake.word().capitalize() + ", " + fake.word().capitalize() if current_meds else "N/A"),
        ("Surgeries or hospitalizations in past 5 years?", yn(surgeries)),
        ("If Yes, describe:", random.choice(["Appendectomy 2022", "Knee replacement 2021", "Gallbladder removal 2023", ""]) if surgeries else "N/A"),
        ("Current tobacco / nicotine user?", yn(tobacco)),
        ("Primary Care Physician", primary_care),
        ("PCP Phone", fake.phone_number()),
        ("PCP Address / Practice", f"{fake.city()} Family Medicine"),
    ]):
        story.append(t)
        story.append(Spacer(1, 0.04 * inch))

    story.append(Spacer(1, 0.05 * inch))
    story.append(Paragraph("SECTION 5 — AUTHORIZATION & SIGNATURE", SECTION_STYLE))
    story.append(Spacer(1, 0.05 * inch))
    story.append(Paragraph(
        "I authorize the release of any medical information necessary to process this enrollment. "
        "I certify that all information provided is true and complete. I understand that "
        "misrepresentation may result in denial of coverage or termination of benefits.",
        BODY_STYLE,
    ))
    story.append(Spacer(1, 0.1 * inch))
    for t in two_col_fields([
        ("Employee Signature", ""),
        ("Date", date.today().strftime("%m/%d/%Y")),
        ("Printed Name", f"{first} {last}"),
        ("Employee ID", str(random.randint(10000, 99999))),
    ]):
        story.append(t)
        story.append(Spacer(1, 0.06 * inch))

    story.append(Spacer(1, 0.08 * inch))
    story.append(Paragraph(
        "HR USE ONLY:  Received by: ____________  Date: __________  Verified: ☐ Yes  ☐ No  "
        "Plan Code: __________  Effective: __________",
        SMALL_STYLE,
    ))

    doc.build(story)
    return filename


# ---------------------------------------------------------------------------
# Form 4: Loss Run Request / Summary Form
# ---------------------------------------------------------------------------

def generate_loss_run(index=0):
    company = fake.company()
    contact = fake.name()
    policy_types = random.sample(
        ["Commercial General Liability", "Commercial Property", "Workers Compensation",
         "Commercial Auto", "Professional Liability", "Umbrella"],
        k=random.randint(2, 4),
    )
    years = 5

    filename = OUTPUT_DIR / f"loss-run-{index:02d}.pdf"
    doc = SimpleDocTemplate(
        str(filename),
        pagesize=letter,
        leftMargin=0.85 * inch,
        rightMargin=0.85 * inch,
        topMargin=0.75 * inch,
        bottomMargin=0.75 * inch,
    )
    story = []

    story.append(Paragraph("ACME INSURANCE GROUP", TITLE_STYLE))
    story.append(Paragraph("Loss Run Report — 5-Year Claims History", SUBTITLE_STYLE))
    story.append(HRFlowable(width="100%", thickness=1.5, color=colors.HexColor("#1a3a5c")))
    story.append(Spacer(1, 0.1 * inch))

    story.append(Paragraph("INSURED INFORMATION", SECTION_STYLE))
    story.append(Spacer(1, 0.05 * inch))
    for t in two_col_fields([
        ("Named Insured", company),
        ("Report Generated", date.today().strftime("%m/%d/%Y")),
        ("Mailing Address", fake.street_address()),
        ("Requested By", contact),
        ("City, State, ZIP", f"{fake.city()}, {fake.state_abbr()} {fake.zipcode()}"),
        ("Broker / Agency", fake.company() + " Insurance Agency"),
    ]):
        story.append(t)
        story.append(Spacer(1, 0.04 * inch))

    for pt in policy_types:
        story.append(Spacer(1, 0.06 * inch))
        story.append(Paragraph(f"LINE OF BUSINESS: {pt.upper()}", SECTION_STYLE))
        story.append(Spacer(1, 0.04 * inch))

        total_paid = 0
        total_reserved = 0
        claim_count = 0

        for yr in range(years):
            policy_year_start = date.today().replace(month=1, day=1) - timedelta(days=(yr + 1) * 365)
            policy_year_end = policy_year_start + timedelta(days=364)
            policy_no = f"AIG-{random.randint(100000, 999999)}-{policy_year_start.year}"

            story.append(Paragraph(
                f"Policy Period: {policy_year_start.strftime('%m/%d/%Y')} – {policy_year_end.strftime('%m/%d/%Y')}   "
                f"Policy #: {policy_no}",
                BODY_STYLE,
            ))

            n_claims = random.choices([0, 1, 2, 3], weights=[50, 30, 15, 5])[0]
            if n_claims == 0:
                story.append(Paragraph("     No claims reported for this policy period.", BODY_STYLE))
                continue

            claim_count += n_claims
            claim_data = [["Claim #", "Date of Loss", "Claimant", "Description", "Paid", "Reserved", "Status"]]
            for c in range(n_claims):
                paid = random.randint(0, 80) * 1000
                reserved = random.randint(0, 30) * 1000
                total_paid += paid
                total_reserved += reserved
                claim_data.append([
                    f"CLM-{random.randint(100000,999999)}",
                    random_date(yr + 1, yr).strftime("%m/%d/%Y"),
                    fake.last_name(),
                    random.choice([
                        "Slip & fall — customer",
                        "Property damage — water",
                        "Bodily injury — auto",
                        "Product liability",
                        "Theft / vandalism",
                        "Wind / hail damage",
                        "Equipment breakdown",
                        "Professional error",
                    ]),
                    f"${paid:,}",
                    f"${reserved:,}",
                    random.choice(["Closed", "Open", "Closed-NP", "Subrogated"]),
                ])

            ct = Table(claim_data, colWidths=[0.9*inch, 0.85*inch, 0.85*inch, 1.45*inch, 0.7*inch, 0.75*inch, 0.75*inch])
            ct.setStyle(TableStyle([
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#2d6a9f")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("FONTSIZE", (0, 0), (-1, -1), 7.5),
                ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#eef3f8")]),
                ("GRID", (0, 0), (-1, -1), 0.4, colors.grey),
                ("LEFTPADDING", (0, 0), (-1, -1), 3),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
            ]))
            story.append(ct)
            story.append(Spacer(1, 0.04 * inch))

        summary = Table(
            [["SUMMARY", f"Total Claims: {claim_count}", f"Total Paid: ${total_paid:,}", f"Total Reserved: ${total_reserved:,}", f"Grand Total: ${total_paid + total_reserved:,}"]],
            colWidths=[1.0*inch, 1.3*inch, 1.3*inch, 1.4*inch, 1.2*inch],
        )
        summary.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#e8edf3")),
            ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
            ("FONTSIZE", (0, 0), (-1, -1), 9),
            ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
            ("LEFTPADDING", (0, 0), (-1, -1), 4),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
        ]))
        story.append(summary)

    story.append(Spacer(1, 0.1 * inch))
    story.append(Paragraph(
        f"This report was generated by ACME Insurance Group on {date.today().strftime('%B %d, %Y')}. "
        "All claim data is as of report date. This document is for underwriting purposes only.",
        SMALL_STYLE,
    ))

    doc.build(story)
    return filename


# ---------------------------------------------------------------------------
# ACORD-style forms (synthetic, non-official)
# ---------------------------------------------------------------------------

def fake_fein() -> str:
    return f"{random.randint(10, 99)}-{random.randint(1000000, 9999999)}"


def fake_acord_id() -> str:
    return f"A{random.randint(100000000, 999999999)}"


def generate_acord_125(index=0):
    company = fake.company().upper()
    contact = fake.name()
    contact_title = random.choice([
        "PRESIDENT", "OWNER", "RISK MANAGER", "CONTROLLER", "CFO", "OPERATIONS DIRECTOR"
    ])
    eff_date = date.today() + timedelta(days=random.randint(3, 45))
    exp_date = eff_date + timedelta(days=365)

    filename = OUTPUT_DIR / f"acord-125-commercial-insurance-application-{index:02d}.pdf"
    doc = SimpleDocTemplate(
        str(filename),
        pagesize=letter,
        leftMargin=0.85 * inch,
        rightMargin=0.85 * inch,
        topMargin=0.75 * inch,
        bottomMargin=0.75 * inch,
    )
    story = []

    story.append(Paragraph("ACORD® 125 (STYLE) — COMMERCIAL INSURANCE APPLICATION", TITLE_STYLE))
    story.append(Paragraph("SYNTHETIC / NON-OFFICIAL SAMPLE — FOR DOCUMENT AI TESTING", SUBTITLE_STYLE))
    story.append(HRFlowable(width="100%", thickness=1.4, color=colors.HexColor("#1a3a5c")))
    story.append(Spacer(1, 0.08 * inch))

    story.append(Paragraph("SECTION 1 — APPLICANT / POLICY INFORMATION", SECTION_STYLE))
    story.append(Spacer(1, 0.04 * inch))
    for table in two_col_fields([
        ("Date (MM/DD/YYYY)", date.today().strftime("%m/%d/%Y")),
        ("Producer", f"{fake.company()} Insurance Services"),
        ("Applicant Name", company),
        ("DBA", random.choice(["N/A", f"{company.split()[0]} GROUP", f"{company.split()[0]} SOLUTIONS"])),
        ("Mailing Address", fake.street_address().upper()),
        ("City / State / ZIP", f"{fake.city().upper()}, {fake.state_abbr()} {fake.zipcode()}"),
        ("FEIN", fake_fein()),
        ("Web Address", f"WWW.{company.replace(' ', '').replace(',', '').replace('.', '')[:20]}.COM"),
        ("Contact Person", contact.upper()),
        ("Contact Title", contact_title),
        ("Phone", fake.phone_number()),
        ("Email", fake.company_email()),
        ("Policy Effective", eff_date.strftime("%m/%d/%Y")),
        ("Policy Expiration", exp_date.strftime("%m/%d/%Y")),
        ("Business Type", random.choice(["CORPORATION", "LLC", "PARTNERSHIP", "INDIVIDUAL"])) ,
        ("Years in Business", str(random.randint(1, 40))),
    ]):
        story.append(table)
        story.append(Spacer(1, 0.04 * inch))

    story.append(Spacer(1, 0.04 * inch))
    story.append(Paragraph("SECTION 2 — LINES OF BUSINESS REQUESTED", SECTION_STYLE))
    lob = {
        "Commercial General Liability": True,
        "Commercial Property": random.random() > 0.2,
        "Commercial Auto": random.random() > 0.4,
        "Workers Compensation": random.random() > 0.45,
        "Umbrella / Excess": random.random() > 0.5,
        "Cyber Liability": random.random() > 0.35,
    }
    for line, selected in lob.items():
        mark = "[X]" if selected else "[ ]"
        story.append(Paragraph(f"{mark}  {line}", BODY_STYLE))

    story.append(Spacer(1, 0.07 * inch))
    story.append(Paragraph("SECTION 3 — PRIOR CARRIER / LOSS HISTORY", SECTION_STYLE))
    for table in two_col_fields([
        ("Current Carrier", random.choice(["Travelers", "The Hartford", "CNA", "Zurich", "Liberty Mutual"])) ,
        ("Policy #", fake_acord_id()),
        ("Any losses in prior 5 years?", yn(random.random() > 0.65)),
        ("Bankruptcy in last 5 years?", yn(random.random() > 0.9)),
        ("Policy cancelled/non-renewed?", yn(random.random() > 0.85)),
        ("Reason", random.choice(["N/A", "Carrier appetite change", "Pricing", "Claims frequency"])),
    ]):
        story.append(table)
        story.append(Spacer(1, 0.04 * inch))

    story.append(Spacer(1, 0.08 * inch))
    story.append(Paragraph("Applicant Signature: ________________________________", BODY_STYLE))
    story.append(Paragraph(f"Date: {date.today().strftime('%m/%d/%Y')}", BODY_STYLE))
    story.append(Spacer(1, 0.08 * inch))
    story.append(Paragraph("This document is a synthetic ACORD-style sample and is not an official ACORD form.", SMALL_STYLE))

    doc.build(story)
    return filename


def generate_acord_126(index=0):
    company = fake.company().upper()
    gross_sales = random.randint(1, 150) * 100000
    payroll = random.randint(1, 90) * 50000
    subcontract_cost = random.randint(0, 30) * 50000
    occ_limit = random.choice(["$1,000,000", "$2,000,000"])
    agg_limit = random.choice(["$2,000,000", "$4,000,000", "$5,000,000"])

    filename = OUTPUT_DIR / f"acord-126-cgl-section-{index:02d}.pdf"
    doc = SimpleDocTemplate(
        str(filename),
        pagesize=letter,
        leftMargin=0.85 * inch,
        rightMargin=0.85 * inch,
        topMargin=0.75 * inch,
        bottomMargin=0.75 * inch,
    )
    story = []

    story.append(Paragraph("ACORD® 126 (STYLE) — COMMERCIAL GENERAL LIABILITY SECTION", TITLE_STYLE))
    story.append(Paragraph("SYNTHETIC / NON-OFFICIAL SAMPLE — FOR DOCUMENT AI TESTING", SUBTITLE_STYLE))
    story.append(HRFlowable(width="100%", thickness=1.4, color=colors.HexColor("#1a3a5c")))
    story.append(Spacer(1, 0.08 * inch))

    story.append(Paragraph("SECTION 1 — NAMED INSURED", SECTION_STYLE))
    for table in two_col_fields([
        ("Applicant", company),
        ("FEIN", fake_fein()),
        ("Business Description", random.choice([
            "RESTAURANT / FOOD SERVICE",
            "JANITORIAL SERVICES",
            "GENERAL CONTRACTING",
            "IT CONSULTING SERVICES",
            "WHOLESALE DISTRIBUTION",
            "MANUFACTURING - LIGHT ASSEMBLY",
        ])),
        ("Years in Business", str(random.randint(1, 35))),
        ("States of Operation", ", ".join(random.sample(["CA", "TX", "FL", "NY", "IL", "GA", "NC", "WA"], k=random.randint(1, 4)))),
        ("Website", f"www.{company.replace(' ', '').replace(',', '').replace('.', '')[:18]}.com"),
    ]):
        story.append(table)
        story.append(Spacer(1, 0.04 * inch))

    story.append(Spacer(1, 0.04 * inch))
    story.append(Paragraph("SECTION 2 — EXPOSURE & LIMITS", SECTION_STYLE))
    for table in two_col_fields([
        ("Estimated Annual Gross Sales", f"${gross_sales:,}"),
        ("Estimated Annual Payroll", f"${payroll:,}"),
        ("Subcontracted Cost", f"${subcontract_cost:,}"),
        ("# Full-Time Employees", str(random.randint(3, 400))),
        ("Occurrence Limit", occ_limit),
        ("General Aggregate", agg_limit),
        ("Products/Completed Ops Aggregate", agg_limit),
        ("Medical Expense (Any one person)", random.choice(["$5,000", "$10,000", "$25,000"])),
    ]):
        story.append(table)
        story.append(Spacer(1, 0.04 * inch))

    story.append(Spacer(1, 0.04 * inch))
    story.append(Paragraph("SECTION 3 — UNDERWRITING QUESTIONS", SECTION_STYLE))
    q_values = [
        ("Any operations involving explosives, blasting, or demolition?", random.random() > 0.9),
        ("Any work above 3 stories in height?", random.random() > 0.75),
        ("Any products manufactured under applicant's own label?", random.random() > 0.55),
        ("Formal written safety program in place?", random.random() > 0.2),
        ("Certificates of insurance collected from subcontractors?", random.random() > 0.25),
        ("Any uninsured/underinsured prior losses in 5 years?", random.random() > 0.7),
    ]
    for question, value in q_values:
        story.append(Paragraph(f"{question}  {yn(value)}", BODY_STYLE))

    story.append(Spacer(1, 0.08 * inch))
    story.append(Paragraph("Producer Signature: ________________________________", BODY_STYLE))
    story.append(Paragraph("Applicant Signature: ________________________________", BODY_STYLE))
    story.append(Paragraph(f"Date: {date.today().strftime('%m/%d/%Y')}", BODY_STYLE))
    story.append(Spacer(1, 0.08 * inch))
    story.append(Paragraph("This document is a synthetic ACORD-style sample and is not an official ACORD form.", SMALL_STYLE))

    doc.build(story)
    return filename


def generate_acord_140(index=0):
    company = fake.company().upper()
    building_count = random.randint(1, 3)

    filename = OUTPUT_DIR / f"acord-140-property-section-{index:02d}.pdf"
    doc = SimpleDocTemplate(
        str(filename),
        pagesize=letter,
        leftMargin=0.85 * inch,
        rightMargin=0.85 * inch,
        topMargin=0.75 * inch,
        bottomMargin=0.75 * inch,
    )
    story = []

    story.append(Paragraph("ACORD® 140 (STYLE) — PROPERTY SECTION", TITLE_STYLE))
    story.append(Paragraph("SYNTHETIC / NON-OFFICIAL SAMPLE — FOR DOCUMENT AI TESTING", SUBTITLE_STYLE))
    story.append(HRFlowable(width="100%", thickness=1.4, color=colors.HexColor("#1a3a5c")))
    story.append(Spacer(1, 0.08 * inch))

    story.append(Paragraph("SECTION 1 — APPLICANT / PREMISES", SECTION_STYLE))
    for table in two_col_fields([
        ("Applicant", company),
        ("FEIN", fake_fein()),
        ("Premises Address", fake.street_address().upper()),
        ("City / State / ZIP", f"{fake.city().upper()}, {fake.state_abbr()} {fake.zipcode()}"),
        ("Occupancy", random.choice(["OFFICE", "RETAIL", "LIGHT MANUFACTURING", "WAREHOUSE", "MIXED USE"])),
        ("Protection Class", random.choice(["2", "3", "4", "5", "6", "7"])),
        ("Construction Type", random.choice(["FRAME", "JOISTED MASONRY", "NON-COMBUSTIBLE", "MASONRY NON-COMBUSTIBLE"])),
        ("Year Built", str(random.randint(1955, 2023))),
    ]):
        story.append(table)
        story.append(Spacer(1, 0.04 * inch))

    story.append(Spacer(1, 0.04 * inch))
    story.append(Paragraph("SECTION 2 — BUILDING / COVERAGE SCHEDULE", SECTION_STYLE))

    schedule_rows = [[
        "Bldg #", "Const", "Sprinkler", "Sq Ft", "Bldg Limit", "BPP Limit", "Deductible"
    ]]
    for building in range(1, building_count + 1):
        sqft = random.randint(1500, 85000)
        schedule_rows.append([
            str(building),
            random.choice(["F", "JM", "NC", "MNC"]),
            random.choice(["Y", "N"]),
            f"{sqft:,}",
            f"${random.randint(3, 80) * 100000:,}",
            f"${random.randint(1, 45) * 50000:,}",
            random.choice(["$1,000", "$2,500", "$5,000", "$10,000"]),
        ])

    schedule = Table(
        schedule_rows,
        colWidths=[0.6 * inch, 0.6 * inch, 0.7 * inch, 0.8 * inch, 1.2 * inch, 1.1 * inch, 1.0 * inch],
    )
    schedule.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#2d6a9f")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("FONTSIZE", (0, 0), (-1, -1), 8),
        ("GRID", (0, 0), (-1, -1), 0.4, colors.grey),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#eef3f8")]),
        ("LEFTPADDING", (0, 0), (-1, -1), 3),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
    ]))
    story.append(schedule)

    story.append(Spacer(1, 0.06 * inch))
    story.append(Paragraph("SECTION 3 — ADDITIONAL COVERAGES", SECTION_STYLE))
    add_cov = [
        "Business Income",
        "Extra Expense",
        "Equipment Breakdown",
        "Ordinance or Law",
        "Sewer Backup",
        "Earthquake",
        "Flood",
    ]
    selected = set(random.sample(add_cov, k=random.randint(2, 5)))
    for cov in add_cov:
        mark = "[X]" if cov in selected else "[ ]"
        story.append(Paragraph(f"{mark}  {cov}", BODY_STYLE))

    story.append(Spacer(1, 0.08 * inch))
    story.append(Paragraph("Applicant Signature: ________________________________", BODY_STYLE))
    story.append(Paragraph(f"Date: {date.today().strftime('%m/%d/%Y')}", BODY_STYLE))
    story.append(Spacer(1, 0.08 * inch))
    story.append(Paragraph("This document is a synthetic ACORD-style sample and is not an official ACORD form.", SMALL_STYLE))

    doc.build(story)
    return filename


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main():
    parser = argparse.ArgumentParser(description="Generate synthetic insurance PDF forms.")
    parser.add_argument("--count", type=int, default=3, help="Number of PDFs to generate per selected type.")
    parser.add_argument(
        "--types",
        nargs="+",
        default=["cyber", "cgl", "health", "lossrun", "acord125", "acord126", "acord140"],
        choices=["cyber", "cgl", "health", "lossrun", "acord125", "acord126", "acord140"],
        help="Form types to generate.",
    )
    args = parser.parse_args()

    generators = {
        "cyber": generate_cyber_application,
        "cgl": generate_cgl_application,
        "health": generate_health_enrollment,
        "lossrun": generate_loss_run,
        "acord125": generate_acord_125,
        "acord126": generate_acord_126,
        "acord140": generate_acord_140,
    }

    total = 0
    print(f"Generating PDFs in: {OUTPUT_DIR}")
    for form_type in args.types:
        gen = generators[form_type]
        for i in range(args.count):
            out = gen(i)
            total += 1
            print(f"  [{form_type:<8}] {out.name}")

    print(f"\nDone. {total} PDFs generated.")


if __name__ == "__main__":
    main()
