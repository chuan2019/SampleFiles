"""
Generate realistic filled insurance questionnaires as PDFs.
Each questionnaire uses a numbered Q&A format with Yes/No checkboxes,
conditional follow-up questions, and narrative answer blocks.

Questionnaire types:
  1. Cyber Security Questionnaire
  2. Workers Compensation Safety Questionnaire
  3. Directors & Officers (D&O) Questionnaire
  4. Property Risk Questionnaire

Requires: pip install reportlab faker
Usage:    uv run python utils/generate_questionnaires.py
"""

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

# ---------------------------------------------------------------------------
# Shared styles
# ---------------------------------------------------------------------------
_styles = getSampleStyleSheet()

TITLE = ParagraphStyle(
    "QTitle",
    parent=_styles["Heading1"],
    fontSize=15,
    spaceAfter=2,
    spaceBefore=0,
    textColor=colors.HexColor("#0d2b4e"),
    alignment=1,
    fontName="Helvetica-Bold",
)
SUBTITLE = ParagraphStyle(
    "QSubtitle",
    parent=_styles["Normal"],
    fontSize=9,
    spaceAfter=10,
    textColor=colors.HexColor("#0d2b4e"),
    alignment=1,
)
SECTION = ParagraphStyle(
    "QSection",
    parent=_styles["Normal"],
    fontSize=10,
    spaceAfter=4,
    spaceBefore=8,
    textColor=colors.white,
    fontName="Helvetica-Bold",
    backColor=colors.HexColor("#0d2b4e"),
    leftIndent=0,
    borderPadding=(3, 6, 3, 6),
)
Q_STYLE = ParagraphStyle(
    "Question",
    parent=_styles["Normal"],
    fontSize=9,
    spaceAfter=2,
    spaceBefore=4,
    fontName="Helvetica-Bold",
    leftIndent=0,
)
A_STYLE = ParagraphStyle(
    "Answer",
    parent=_styles["Normal"],
    fontSize=9,
    spaceAfter=2,
    leftIndent=16,
)
FOLLOWUP = ParagraphStyle(
    "FollowUp",
    parent=_styles["Normal"],
    fontSize=9,
    spaceAfter=2,
    spaceBefore=1,
    leftIndent=28,
    textColor=colors.HexColor("#333333"),
)
NARRATIVE = ParagraphStyle(
    "Narrative",
    parent=_styles["Normal"],
    fontSize=9,
    spaceAfter=4,
    spaceBefore=1,
    leftIndent=28,
    textColor=colors.HexColor("#222222"),
    fontName="Helvetica-Oblique",
)
FIELD_LABEL = ParagraphStyle(
    "FieldLabel",
    parent=_styles["Normal"],
    fontSize=8,
    textColor=colors.HexColor("#555555"),
    spaceAfter=0,
)
FIELD_VALUE = ParagraphStyle(
    "FieldValue",
    parent=_styles["Normal"],
    fontSize=9,
    spaceAfter=2,
)
SMALL = ParagraphStyle(
    "QSmall",
    parent=_styles["Normal"],
    fontSize=7,
    textColor=colors.grey,
)

YES = "[Yes]"
NO  = " [No]"


def yn(val: bool) -> str:
    return YES if val else NO


def yesno_row(val: bool) -> str:
    """Inline Yes / No with the selected one bold-bracketed."""
    if val:
        return "<b>[Yes]</b>  No"
    return "Yes  <b>[No]</b>"


def header_table(fields: list[tuple[str, str]]) -> Table:
    """Two-column label/value header block."""
    rows = []
    for i in range(0, len(fields), 2):
        l = fields[i]
        r = fields[i + 1] if i + 1 < len(fields) else ("", "")
        rows.append([
            Paragraph(l[0], FIELD_LABEL), Paragraph(str(l[1]), FIELD_VALUE),
            Paragraph(r[0], FIELD_LABEL), Paragraph(str(r[1]), FIELD_VALUE),
        ])
    t = Table(rows, colWidths=[1.3*inch, 2.1*inch, 1.3*inch, 2.1*inch])
    t.setStyle(TableStyle([
        ("VALIGN",        (0, 0), (-1, -1), "BOTTOM"),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 1),
        ("TOPPADDING",    (0, 0), (-1, -1), 1),
        ("LINEBELOW",     (1, 0), (1, -1), 0.5, colors.HexColor("#aaaaaa")),
        ("LINEBELOW",     (3, 0), (3, -1), 0.5, colors.HexColor("#aaaaaa")),
        ("LEFTPADDING",   (0, 0), (-1, -1), 0),
        ("RIGHTPADDING",  (0, 0), (-1, -1), 4),
    ]))
    return t


def q(number: str, text: str) -> Paragraph:
    return Paragraph(f"{number}.  {text}", Q_STYLE)


def answer(val: bool, extra: str = "") -> Paragraph:
    line = f"<b>{yn(val)}</b>"
    if extra:
        line += f"&nbsp;&nbsp;&nbsp;{extra}"
    return Paragraph(line, A_STYLE)


def followup(text: str, value: str) -> list:
    """Indented follow-up label + value line."""
    return [
        Paragraph(f"<i>{text}</i>  {value}", FOLLOWUP),
    ]


def narrative(text: str) -> Paragraph:
    return Paragraph(text, NARRATIVE)


def divider() -> HRFlowable:
    return HRFlowable(width="100%", thickness=0.4, color=colors.HexColor("#cccccc"))


def random_date(years_ago_max=5, years_ago_min=0):
    start = date.today() - timedelta(days=years_ago_max * 365)
    end   = date.today() - timedelta(days=years_ago_min * 365)
    return start + timedelta(days=random.randint(0, (end - start).days))


def new_doc(filename: Path) -> SimpleDocTemplate:
    return SimpleDocTemplate(
        str(filename),
        pagesize=letter,
        leftMargin=0.85 * inch,
        rightMargin=0.85 * inch,
        topMargin=0.75 * inch,
        bottomMargin=0.75 * inch,
    )


# ---------------------------------------------------------------------------
# 1. Cyber Security Questionnaire
# ---------------------------------------------------------------------------

def generate_cyber_questionnaire(index: int = 0) -> Path:
    company  = fake.company()
    contact  = fake.name()
    title    = random.choice(["CISO", "CTO", "IT Director", "VP of Technology", "Head of IT Security"])
    industry = random.choice([
        "Healthcare", "Financial Services", "Technology", "Manufacturing",
        "Retail", "Legal", "Education", "Government Contractor",
    ])
    employees = random.randint(25, 5000)
    revenue   = random.choice(["<$5M", "$5M–$25M", "$25M–$100M", "$100M–$500M", ">$500M"])
    eff_date  = date.today() + timedelta(days=random.randint(7, 60))

    # Security posture (random but internally consistent)
    uses_cloud           = random.random() > 0.15
    cloud_providers      = random.sample(["AWS", "Azure", "GCP", "Oracle Cloud"], k=random.randint(1, 3)) if uses_cloud else []
    mfa_all              = random.random() > 0.3
    mfa_privileged       = mfa_all or random.random() > 0.4
    has_edr              = random.random() > 0.35
    edr_vendor           = random.choice(["CrowdStrike Falcon", "SentinelOne", "Microsoft Defender", "Carbon Black"]) if has_edr else ""
    has_siem             = random.random() > 0.5
    siem_vendor          = random.choice(["Splunk", "Microsoft Sentinel", "IBM QRadar", "Elastic SIEM"]) if has_siem else ""
    has_vuln_scan        = random.random() > 0.4
    scan_freq            = random.choice(["Weekly", "Monthly", "Quarterly"]) if has_vuln_scan else ""
    has_patch_mgmt       = random.random() > 0.25
    patch_sla_critical   = random.choice(["24 hours", "48 hours", "7 days", "30 days"]) if has_patch_mgmt else ""
    has_backup           = random.random() > 0.1
    backup_freq          = random.choice(["Daily", "Twice daily", "Real-time / continuous"]) if has_backup else ""
    backup_offsite       = has_backup and random.random() > 0.2
    backup_tested        = has_backup and random.random() > 0.3
    backup_test_date     = random_date(1, 0).strftime("%m/%d/%Y") if backup_tested else ""
    has_ir_plan          = random.random() > 0.4
    ir_test_date         = random_date(2, 0).strftime("%m/%d/%Y") if has_ir_plan and random.random() > 0.3 else ""
    has_awareness_train  = random.random() > 0.35
    train_freq           = random.choice(["Annually", "Semi-annually", "Quarterly"]) if has_awareness_train else ""
    phishing_sim         = has_awareness_train and random.random() > 0.4
    has_email_filter     = random.random() > 0.25
    email_vendor         = random.choice(["Proofpoint", "Mimecast", "Microsoft Defender for Office 365", "Barracuda"]) if has_email_filter else ""
    has_dlp              = random.random() > 0.55
    has_pam              = random.random() > 0.5
    pam_vendor           = random.choice(["CyberArk", "BeyondTrust", "Thycotic", "HashiCorp Vault"]) if has_pam else ""
    has_network_seg      = random.random() > 0.45
    has_waf              = random.random() > 0.5
    prior_breach         = random.random() > 0.75
    prior_breach_year    = str(random_date(5, 1).year) if prior_breach else ""
    prior_breach_type    = random.choice(["Ransomware", "Phishing / BEC", "Data exfiltration", "Unauthorized access"]) if prior_breach else ""
    prior_notified       = prior_breach and random.random() > 0.4
    stores_pii           = random.random() > 0.2
    pii_count            = random.choice(["<1,000", "1,000–10,000", "10,000–100,000", ">100,000"]) if stores_pii else ""
    stores_phi           = industry == "Healthcare" or random.random() > 0.85
    stores_pci           = random.random() > 0.5
    pci_compliant        = stores_pci and random.random() > 0.3
    third_party_access   = random.random() > 0.3
    remote_workers_pct   = random.choice([0, 10, 20, 30, 40, 50, 60, 75, 100])

    filename = OUTPUT_DIR / f"cyber-security-questionnaire-{index:02d}.pdf"
    doc  = new_doc(filename)
    story = []

    story.append(Paragraph("ACME INSURANCE GROUP", TITLE))
    story.append(Paragraph("Cyber Security Questionnaire", SUBTITLE))
    story.append(HRFlowable(width="100%", thickness=1.5, color=colors.HexColor("#0d2b4e")))
    story.append(Spacer(1, 0.08*inch))

    story.append(header_table([
        ("Named Insured",        company),
        ("Industry",             industry),
        ("Contact Name",         contact),
        ("Title",                title),
        ("Phone",                fake.phone_number()),
        ("Email",                fake.company_email()),
        ("Annual Revenue",       revenue),
        ("# Employees",          str(employees)),
        ("Requested Eff. Date",  eff_date.strftime("%m/%d/%Y")),
        ("Date Completed",       date.today().strftime("%m/%d/%Y")),
    ]))
    story.append(Spacer(1, 0.1*inch))

    # --- Section A: IT Environment ---
    story.append(Paragraph("A.  IT ENVIRONMENT", SECTION))

    story.append(q("A1", "Does the organization use cloud computing services (IaaS, PaaS, or SaaS)?"))
    story.append(answer(uses_cloud))
    if uses_cloud:
        story.extend(followup("Cloud provider(s):", ", ".join(cloud_providers)))

    story.append(q("A2", "What percentage of the workforce is remote or hybrid?"))
    story.append(Paragraph(f"     {remote_workers_pct}%", A_STYLE))

    story.append(q("A3", "Does the organization engage third-party vendors with access to its networks or data?"))
    story.append(answer(third_party_access))
    if third_party_access:
        story.extend(followup("Are third parties required to maintain cyber insurance?", yn(random.random() > 0.4)))
        story.extend(followup("Is third-party access reviewed at least annually?",       yn(random.random() > 0.35)))

    story.append(divider())

    # --- Section B: Access Controls ---
    story.append(Paragraph("B.  ACCESS CONTROLS & AUTHENTICATION", SECTION))

    story.append(q("B1", "Is Multi-Factor Authentication (MFA) enforced for ALL remote access (VPN, RDP, cloud portals)?"))
    story.append(answer(mfa_all))

    story.append(q("B2", "Is MFA enforced for all privileged / administrator accounts?"))
    story.append(answer(mfa_privileged))

    story.append(q("B3", "Does the organization use a Privileged Access Management (PAM) solution?"))
    story.append(answer(has_pam))
    if has_pam:
        story.extend(followup("PAM solution:", pam_vendor))

    story.append(q("B4", "Are user access rights reviewed (recertified) at least annually?"))
    story.append(answer(random.random() > 0.4))

    story.append(q("B5", "Is the principle of least privilege applied to user and service accounts?"))
    story.append(answer(random.random() > 0.35))

    story.append(divider())

    # --- Section C: Endpoint & Network Security ---
    story.append(Paragraph("C.  ENDPOINT & NETWORK SECURITY", SECTION))

    story.append(q("C1", "Are Endpoint Detection & Response (EDR) or Extended Detection & Response (XDR) tools deployed on all endpoints?"))
    story.append(answer(has_edr))
    if has_edr:
        story.extend(followup("EDR/XDR solution:", edr_vendor))

    story.append(q("C2", "Does the organization use a Security Information & Event Management (SIEM) or managed SOC service?"))
    story.append(answer(has_siem))
    if has_siem:
        story.extend(followup("SIEM / SOC provider:", siem_vendor))

    story.append(q("C3", "Is the organization's network segmented to limit lateral movement?"))
    story.append(answer(has_network_seg))

    story.append(q("C4", "Is a Web Application Firewall (WAF) deployed for internet-facing applications?"))
    story.append(answer(has_waf))

    story.append(q("C5", "Is a vulnerability scanning program in place?"))
    story.append(answer(has_vuln_scan))
    if has_vuln_scan:
        story.extend(followup("Scanning frequency:", scan_freq))

    story.append(q("C6", "Does the organization have a formal patch management program?"))
    story.append(answer(has_patch_mgmt))
    if has_patch_mgmt:
        story.extend(followup("SLA for critical patches:", patch_sla_critical))

    story.append(divider())

    # --- Section D: Email & Data Security ---
    story.append(Paragraph("D.  EMAIL, DATA & APPLICATION SECURITY", SECTION))

    story.append(q("D1", "Is an email filtering / anti-phishing solution in place?"))
    story.append(answer(has_email_filter))
    if has_email_filter:
        story.extend(followup("Email security vendor:", email_vendor))

    story.append(q("D2", "Is Data Loss Prevention (DLP) technology deployed?"))
    story.append(answer(has_dlp))

    story.append(q("D3", "Does the organization store, process, or transmit Personally Identifiable Information (PII)?"))
    story.append(answer(stores_pii))
    if stores_pii:
        story.extend(followup("Approximate number of PII records:", pii_count))

    story.append(q("D4", "Does the organization store, process, or transmit Protected Health Information (PHI)?"))
    story.append(answer(stores_phi))

    story.append(q("D5", "Does the organization process credit/debit card data (PCI DSS scope)?"))
    story.append(answer(stores_pci))
    if stores_pci:
        story.extend(followup("PCI DSS compliant (validated by QSA)?", yn(pci_compliant)))

    story.append(divider())

    # --- Section E: Backup & Recovery ---
    story.append(Paragraph("E.  BACKUP & DISASTER RECOVERY", SECTION))

    story.append(q("E1", "Are backups of all critical systems and data performed regularly?"))
    story.append(answer(has_backup))
    if has_backup:
        story.extend(followup("Backup frequency:",                         backup_freq))
        story.extend(followup("Backups stored offline/offsite/air-gapped?", yn(backup_offsite)))
        story.extend(followup("Backups tested for successful restoration?", yn(backup_tested)))
        if backup_tested:
            story.extend(followup("Date of most recent restore test:",      backup_test_date))

    story.append(q("E2", "Does the organization have a documented Disaster Recovery Plan (DRP)?"))
    story.append(answer(random.random() > 0.4))

    story.append(divider())

    # --- Section F: Incident Response & Training ---
    story.append(Paragraph("F.  INCIDENT RESPONSE & SECURITY AWARENESS", SECTION))

    story.append(q("F1", "Does the organization have a documented and tested Incident Response Plan (IRP)?"))
    story.append(answer(has_ir_plan))
    if has_ir_plan and ir_test_date:
        story.extend(followup("Date of most recent IRP tabletop exercise:", ir_test_date))

    story.append(q("F2", "Has the organization retained a cyber incident response retainer or panel firm?"))
    story.append(answer(random.random() > 0.55))

    story.append(q("F3", "Is mandatory security awareness training provided to all employees?"))
    story.append(answer(has_awareness_train))
    if has_awareness_train:
        story.extend(followup("Training frequency:", train_freq))
        story.extend(followup("Simulated phishing exercises conducted?", yn(phishing_sim)))

    story.append(divider())

    # --- Section G: Prior Incidents ---
    story.append(Paragraph("G.  PRIOR INCIDENTS & CLAIMS", SECTION))

    story.append(q("G1", "Has the organization experienced a ransomware attack, data breach, or cyber extortion event in the past five (5) years?"))
    story.append(answer(prior_breach))
    if prior_breach:
        story.extend(followup("Year of incident:",          prior_breach_year))
        story.extend(followup("Nature of incident:",        prior_breach_type))
        story.extend(followup("Regulatory notifications made?", yn(prior_notified)))
        story.extend(followup("Claim filed with prior insurer?", yn(random.random() > 0.35)))
        story.append(Paragraph("Describe remediation steps taken:", FOLLOWUP))
        story.append(narrative(
            random.choice([
                "Engaged forensic IR firm; isolated affected systems; restored from clean backups; "
                "deployed EDR across all endpoints; implemented MFA for all remote access.",
                "Contained incident within 48 hours; notified affected individuals; "
                "engaged outside counsel; implemented additional network segmentation.",
                "Rebuilt affected servers from clean images; rotated all credentials; "
                "conducted full vulnerability assessment; enhanced monitoring.",
            ])
        ))

    story.append(q("G2", "Is the organization aware of any circumstances that may give rise to a cyber-related claim?"))
    story.append(answer(False))

    story.append(Spacer(1, 0.1*inch))

    # --- Signature ---
    story.append(Paragraph("ATTESTATION & SIGNATURE", SECTION))
    story.append(Spacer(1, 0.04*inch))
    story.append(Paragraph(
        "The undersigned authorized officer of the applicant declares, to the best of their knowledge "
        "and belief, that the statements in this questionnaire are true and complete. This questionnaire "
        "is submitted as part of the application for cyber liability insurance.",
        A_STYLE,
    ))
    story.append(Spacer(1, 0.08*inch))
    story.append(header_table([
        ("Signature",     ""),
        ("Date",          date.today().strftime("%m/%d/%Y")),
        ("Printed Name",  contact),
        ("Title",         title),
    ]))
    story.append(Spacer(1, 0.08*inch))
    story.append(Paragraph(
        "FOR UNDERWRITER USE ONLY — Score: ____  Tier: ____  Decision: ☐ Bind  ☐ Refer  ☐ Decline  "
        "Reviewed by: ____________  Date: __________",
        SMALL,
    ))

    doc.build(story)
    return filename


# ---------------------------------------------------------------------------
# 2. Workers Compensation Safety Questionnaire
# ---------------------------------------------------------------------------

def generate_wc_questionnaire(index: int = 0) -> Path:
    company    = fake.company()
    contact    = fake.name()
    title      = random.choice(["Safety Manager", "HR Director", "Operations Manager", "Owner", "COO"])
    industry   = random.choice([
        "Construction — general contractor",
        "Manufacturing — light assembly",
        "Warehousing & distribution",
        "Healthcare — home health aides",
        "Landscaping & tree service",
        "Janitorial & cleaning services",
        "Auto repair & body shop",
        "Food processing & packaging",
    ])
    employees_ft  = random.randint(10, 800)
    employees_pt  = random.randint(0, employees_ft // 3)
    payroll       = f"${random.randint(400, 25000) * 1000:,}"
    mod_factor    = round(random.uniform(0.72, 1.45), 2)
    eff_date      = date.today() + timedelta(days=random.randint(7, 60))

    has_safety_program   = random.random() > 0.25
    written_iipp         = has_safety_program and random.random() > 0.2
    safety_committee     = has_safety_program and random.random() > 0.35
    safety_training_freq = random.choice(["At hire + annually", "At hire only", "Quarterly", "Monthly"]) if has_safety_program else "None"
    has_ppe_program      = random.random() > 0.3
    has_forklift         = random.random() > 0.5
    forklift_certified   = has_forklift and random.random() > 0.2
    has_heavy_equip      = random.random() > 0.4
    has_drug_test        = random.random() > 0.35
    drug_test_type       = random.choice(["Pre-employment only", "Pre-employment + random", "Post-incident + random"]) if has_drug_test else ""
    has_ergonomics       = random.random() > 0.5
    has_return_to_work   = random.random() > 0.45
    has_subcontractors   = random.random() > 0.4
    subs_certs_required  = has_subcontractors and random.random() > 0.3
    prior_claims_count   = random.choices([0, 1, 2, 3, 4, 5], weights=[35, 25, 20, 10, 6, 4])[0]
    prior_claims_amount  = f"${random.randint(prior_claims_count * 5, prior_claims_count * 80 + 5) * 1000:,}" if prior_claims_count else "$0"
    osha_violations      = random.random() > 0.8
    osha_desc            = random.choice([
        "Citation for inadequate lockout/tagout procedures — corrected.",
        "Citation for missing safety data sheets — corrected within 10 days.",
        "Citation for inadequate fall protection — corrective action completed.",
    ]) if osha_violations else ""

    filename = OUTPUT_DIR / f"wc-safety-questionnaire-{index:02d}.pdf"
    doc  = new_doc(filename)
    story = []

    story.append(Paragraph("ACME INSURANCE GROUP", TITLE))
    story.append(Paragraph("Workers Compensation — Safety Questionnaire", SUBTITLE))
    story.append(HRFlowable(width="100%", thickness=1.5, color=colors.HexColor("#0d2b4e")))
    story.append(Spacer(1, 0.08*inch))

    story.append(header_table([
        ("Named Insured",          company),
        ("Industry / Operations",  industry),
        ("Safety Contact",         contact),
        ("Title",                  title),
        ("Phone",                  fake.phone_number()),
        ("Email",                  fake.company_email()),
        ("Full-Time Employees",    str(employees_ft)),
        ("Part-Time Employees",    str(employees_pt)),
        ("Annual Payroll",         payroll),
        ("Experience Mod (EMR)",   str(mod_factor)),
        ("Requested Eff. Date",    eff_date.strftime("%m/%d/%Y")),
        ("Date Completed",         date.today().strftime("%m/%d/%Y")),
    ]))
    story.append(Spacer(1, 0.1*inch))

    # Section A
    story.append(Paragraph("A.  SAFETY PROGRAM & MANAGEMENT", SECTION))

    story.append(q("A1", "Does the organization have a formal, written safety program?"))
    story.append(answer(has_safety_program))

    story.append(q("A2", "Is there a written Illness & Injury Prevention Program (IIPP) or equivalent?"))
    story.append(answer(written_iipp))

    story.append(q("A3", "Is a safety committee or joint labor-management safety team in place?"))
    story.append(answer(safety_committee))
    if safety_committee:
        story.extend(followup("Meeting frequency:", random.choice(["Monthly", "Quarterly", "As needed"])))

    story.append(q("A4", "How frequently is safety training provided to employees?"))
    story.append(Paragraph(f"     {safety_training_freq}", A_STYLE))

    story.append(q("A5", "Is a dedicated safety officer or safety director employed?"))
    story.append(answer(has_safety_program and random.random() > 0.45))

    story.append(divider())

    # Section B
    story.append(Paragraph("B.  HAZARD CONTROL & PPE", SECTION))

    story.append(q("B1", "Is a Personal Protective Equipment (PPE) program in place, including hazard assessments?"))
    story.append(answer(has_ppe_program))

    story.append(q("B2", "Are lockout/tagout (LOTO) procedures implemented for all energy-control points?"))
    story.append(answer(random.random() > 0.3))

    story.append(q("B3", "Are forklifts or powered industrial trucks used in operations?"))
    story.append(answer(has_forklift))
    if has_forklift:
        story.extend(followup("Are all forklift operators OSHA-certified?", yn(forklift_certified)))
        story.extend(followup("Frequency of forklift inspections:", random.choice(["Daily pre-shift", "Weekly", "Monthly"])))

    story.append(q("B4", "Is heavy equipment or machinery operated (cranes, aerial lifts, excavators, etc.)?"))
    story.append(answer(has_heavy_equip))
    if has_heavy_equip:
        story.extend(followup("Are operators licensed/certified per applicable regulations?", yn(random.random() > 0.2)))

    story.append(q("B5", "Is there exposure to chemicals, solvents, or hazardous materials?"))
    chem = random.random() > 0.5
    story.append(answer(chem))
    if chem:
        story.extend(followup("Are Safety Data Sheets (SDS) maintained and accessible?", yn(random.random() > 0.2)))
        story.extend(followup("Is hazardous communication (HazCom) training provided?",  yn(random.random() > 0.25)))

    story.append(divider())

    # Section C
    story.append(Paragraph("C.  HIRING, SCREENING & SUBSTANCE ABUSE", SECTION))

    story.append(q("C1", "Are pre-employment background checks conducted for all new hires?"))
    story.append(answer(random.random() > 0.35))

    story.append(q("C2", "Is a drug and alcohol testing program in place?"))
    story.append(answer(has_drug_test))
    if has_drug_test:
        story.extend(followup("Testing scope:", drug_test_type))

    story.append(q("C3", "Are physical / functional capacity examinations required for safety-sensitive positions?"))
    story.append(answer(random.random() > 0.55))

    story.append(divider())

    # Section D
    story.append(Paragraph("D.  ERGONOMICS & SPECIAL PROGRAMS", SECTION))

    story.append(q("D1", "Is an ergonomics program or musculoskeletal disorder (MSD) prevention program in place?"))
    story.append(answer(has_ergonomics))

    story.append(q("D2", "Does the organization have a formal Return-to-Work / Modified Duty program?"))
    story.append(answer(has_return_to_work))
    if has_return_to_work:
        story.extend(followup("Modified duty positions available:", yn(random.random() > 0.25)))

    story.append(q("D3", "Are subcontractors used in operations?"))
    story.append(answer(has_subcontractors))
    if has_subcontractors:
        story.extend(followup("Are subcontractors required to carry WC insurance (certificates collected)?", yn(subs_certs_required)))
        story.extend(followup("Are subcontractors included in safety orientations?", yn(random.random() > 0.45)))

    story.append(divider())

    # Section E
    story.append(Paragraph("E.  CLAIMS HISTORY & REGULATORY COMPLIANCE", SECTION))

    story.append(q("E1", "How many workers compensation claims were filed in the past three (3) years?"))
    story.append(Paragraph(f"     {prior_claims_count} claim(s)  —  Total incurred: {prior_claims_amount}", A_STYLE))

    story.append(q("E2", "Has the organization received any OSHA citations or penalties in the past three (3) years?"))
    story.append(answer(osha_violations))
    if osha_violations:
        story.extend(followup("Describe citation and corrective actions taken:", ""))
        story.append(narrative(osha_desc))

    story.append(q("E3", "Has WC coverage been cancelled or non-renewed by a carrier in the past three (3) years?"))
    story.append(answer(False))

    story.append(Spacer(1, 0.1*inch))
    story.append(Paragraph("ATTESTATION & SIGNATURE", SECTION))
    story.append(Spacer(1, 0.04*inch))
    story.append(Paragraph(
        "The undersigned certifies that the information provided is accurate and complete to the best "
        "of their knowledge, and that the organization's safety practices are consistent with the "
        "representations made herein.",
        A_STYLE,
    ))
    story.append(Spacer(1, 0.08*inch))
    story.append(header_table([
        ("Signature",    ""),
        ("Date",         date.today().strftime("%m/%d/%Y")),
        ("Printed Name", contact),
        ("Title",        title),
    ]))

    doc.build(story)
    return filename


# ---------------------------------------------------------------------------
# 3. Directors & Officers (D&O) Questionnaire
# ---------------------------------------------------------------------------

def generate_do_questionnaire(index: int = 0) -> Path:
    company      = fake.company()
    contact      = fake.name()
    title        = random.choice(["General Counsel", "CFO", "Corporate Secretary", "CEO", "COO"])
    entity_type  = random.choice(["Corporation", "LLC", "Non-Profit 501(c)(3)", "Partnership", "Public Company"])
    state_incorp = fake.state_abbr()
    yr_formed    = random.randint(1988, 2022)
    revenue      = random.choice(["<$1M", "$1M–$5M", "$5M–$25M", "$25M–$100M", "$100M–$500M", ">$500M"])
    assets       = random.choice(["<$2M", "$2M–$10M", "$10M–$50M", "$50M–$250M", ">$250M"])
    board_size   = random.randint(3, 15)
    ind_directors = random.randint(1, board_size - 1)
    officers_count = random.randint(2, 10)
    eff_date     = date.today() + timedelta(days=random.randint(7, 60))

    is_public          = entity_type == "Public Company"
    has_audit_cmte     = is_public or random.random() > 0.4
    has_comp_cmte      = is_public or random.random() > 0.5
    has_governance     = random.random() > 0.45
    has_coi_policy     = random.random() > 0.3
    has_whistleblower  = random.random() > 0.45
    has_clawback       = is_public or random.random() > 0.6
    has_audited_fin    = random.random() > 0.25
    auditor            = random.choice(["Deloitte", "PwC", "EY", "KPMG", "BDO", "RSM", "Local CPA firm"]) if has_audited_fin else ""
    debt_covenants     = random.random() > 0.5
    covenant_breach    = debt_covenants and random.random() > 0.85
    pending_litigation = random.random() > 0.7
    litigation_desc    = random.choice([
        "Employment discrimination claim filed by former employee — being defended by outside counsel.",
        "Shareholder derivative action related to executive compensation — motion to dismiss pending.",
        "Breach of contract dispute with former vendor — mediation scheduled.",
        "EEOC charge alleging wrongful termination — under investigation.",
    ]) if pending_litigation else ""
    sec_investigation  = is_public and random.random() > 0.85
    prior_do_claim     = random.random() > 0.8
    mergers_planned    = random.random() > 0.7
    merger_desc        = random.choice([
        "Acquisition of a regional competitor expected to close within 12 months.",
        "Strategic merger discussions ongoing — no definitive agreement signed.",
        "Planned divestiture of a non-core business unit.",
    ]) if mergers_planned else ""
    ipo_planned        = not is_public and random.random() > 0.88

    filename = OUTPUT_DIR / f"do-questionnaire-{index:02d}.pdf"
    doc  = new_doc(filename)
    story = []

    story.append(Paragraph("ACME INSURANCE GROUP", TITLE))
    story.append(Paragraph("Directors & Officers Liability — Management Questionnaire", SUBTITLE))
    story.append(HRFlowable(width="100%", thickness=1.5, color=colors.HexColor("#0d2b4e")))
    story.append(Spacer(1, 0.08*inch))

    story.append(header_table([
        ("Named Insured",            company),
        ("Entity Type",              entity_type),
        ("State of Incorporation",   state_incorp),
        ("Year Formed",              str(yr_formed)),
        ("Primary Contact",          contact),
        ("Title",                    title),
        ("Phone",                    fake.phone_number()),
        ("Email",                    fake.company_email()),
        ("Annual Revenue",           revenue),
        ("Total Assets",             assets),
        ("Requested Eff. Date",      eff_date.strftime("%m/%d/%Y")),
        ("Date Completed",           date.today().strftime("%m/%d/%Y")),
    ]))
    story.append(Spacer(1, 0.1*inch))

    # Section A
    story.append(Paragraph("A.  GOVERNANCE STRUCTURE", SECTION))

    story.append(q("A1", "What is the total number of directors on the board?"))
    story.append(Paragraph(f"     {board_size} directors  ({ind_directors} independent)", A_STYLE))

    story.append(q("A2", "What is the total number of executive officers?"))
    story.append(Paragraph(f"     {officers_count}", A_STYLE))

    story.append(q("A3", "Does the board have an Audit Committee composed of independent directors?"))
    story.append(answer(has_audit_cmte))

    story.append(q("A4", "Does the board have a Compensation / Remuneration Committee?"))
    story.append(answer(has_comp_cmte))

    story.append(q("A5", "Does the organization have a written Corporate Governance policy or charter?"))
    story.append(answer(has_governance))

    story.append(q("A6", "Is a formal Conflict of Interest policy in place and acknowledged by all directors and officers?"))
    story.append(answer(has_coi_policy))

    story.append(q("A7", "Does the organization have a Whistleblower / anonymous reporting hotline?"))
    story.append(answer(has_whistleblower))

    story.append(q("A8", "Is an executive compensation clawback policy in place?"))
    story.append(answer(has_clawback))

    story.append(divider())

    # Section B
    story.append(Paragraph("B.  FINANCIAL CONDITION", SECTION))

    story.append(q("B1", "Are the organization's financial statements audited annually by an independent CPA?"))
    story.append(answer(has_audited_fin))
    if has_audited_fin:
        story.extend(followup("Auditing firm:", auditor))
        story.extend(followup("Most recent audit opinion:", random.choice(["Unqualified (clean)", "Qualified", "Adverse", "Disclaimer"])))

    story.append(q("B2", "Does the organization have outstanding debt with financial covenant requirements?"))
    story.append(answer(debt_covenants))
    if debt_covenants:
        story.extend(followup("Has the organization been in breach of any covenant in the past 24 months?", yn(covenant_breach)))

    story.append(q("B3", "Has the organization filed for, or is it contemplating, bankruptcy or insolvency proceedings?"))
    story.append(answer(False))

    story.append(q("B4", "Has there been a restatement of financial statements in the past three (3) years?"))
    story.append(answer(random.random() > 0.9))

    story.append(divider())

    # Section C
    story.append(Paragraph("C.  LITIGATION & REGULATORY MATTERS", SECTION))

    story.append(q("C1", "Are there any pending or threatened lawsuits, claims, or regulatory investigations against the organization, its directors, or officers?"))
    story.append(answer(pending_litigation))
    if pending_litigation:
        story.extend(followup("Describe matter(s):", ""))
        story.append(narrative(litigation_desc))

    story.append(q("C2", "Has the organization been subject to any SEC, FTC, DOJ, or other regulatory inquiry in the past five (5) years?"))
    story.append(answer(sec_investigation))

    story.append(q("C3", "Has the organization or any director/officer been subject to a formal government investigation?"))
    story.append(answer(random.random() > 0.9))

    story.append(q("C4", "Has any D&O claim been made against the organization or its directors/officers in the past five (5) years?"))
    story.append(answer(prior_do_claim))

    story.append(divider())

    # Section D
    story.append(Paragraph("D.  MATERIAL TRANSACTIONS & STRUCTURAL CHANGES", SECTION))

    story.append(q("D1", "Is the organization planning or currently engaged in any merger, acquisition, divestiture, or significant restructuring?"))
    story.append(answer(mergers_planned))
    if mergers_planned:
        story.extend(followup("Describe:", ""))
        story.append(narrative(merger_desc))

    story.append(q("D2", "Is the organization planning an Initial Public Offering (IPO) or other public listing?"))
    story.append(answer(ipo_planned))

    story.append(q("D3", "Has there been a change of majority ownership or control in the past 24 months?"))
    story.append(answer(random.random() > 0.8))

    story.append(q("D4", "Has the organization undergone a significant reduction in force (>10% of workforce) in the past 12 months?"))
    story.append(answer(random.random() > 0.75))

    story.append(Spacer(1, 0.1*inch))
    story.append(Paragraph("ATTESTATION & SIGNATURE", SECTION))
    story.append(Spacer(1, 0.04*inch))
    story.append(Paragraph(
        "The undersigned authorized officer affirms that the information contained in this questionnaire "
        "is true, accurate, and complete, and that no material information has been omitted. "
        "This questionnaire forms part of the application for Directors & Officers Liability insurance.",
        A_STYLE,
    ))
    story.append(Spacer(1, 0.08*inch))
    story.append(header_table([
        ("Signature",    ""),
        ("Date",         date.today().strftime("%m/%d/%Y")),
        ("Printed Name", contact),
        ("Title",        title),
    ]))

    doc.build(story)
    return filename


# ---------------------------------------------------------------------------
# 4. Property Risk Questionnaire
# ---------------------------------------------------------------------------

def generate_property_questionnaire(index: int = 0) -> Path:
    company      = fake.company()
    contact      = fake.name()
    title        = random.choice(["Facilities Manager", "Property Manager", "Owner", "CFO", "COO"])
    occupancy    = random.choice([
        "Office building",
        "Retail store",
        "Warehouse / distribution center",
        "Light manufacturing",
        "Restaurant / food service",
        "Medical / dental office",
        "Hotel / motel",
        "Mixed-use commercial",
    ])
    yr_built     = random.randint(1955, 2020)
    construction = random.choice(["Frame", "Joisted Masonry", "Non-Combustible", "Masonry Non-Combustible", "Fire Resistive"])
    stories      = random.randint(1, 12)
    sq_ft        = random.randint(2000, 200000)
    building_val = f"${random.randint(200, 10000) * 1000:,}"
    contents_val = f"${random.randint(50, 3000) * 1000:,}"
    biz_income   = random.random() > 0.35
    bi_limit     = f"${random.randint(100, 2000) * 1000:,}" if biz_income else ""
    owned        = random.random() > 0.45
    num_locations = random.randint(1, 8)
    eff_date     = date.today() + timedelta(days=random.randint(7, 60))

    has_sprinklers      = random.random() > 0.35
    sprinkler_pct       = random.choice([25, 50, 75, 100]) if has_sprinklers else 0
    has_fire_alarm      = random.random() > 0.2
    fire_alarm_type     = random.choice(["Local alarm only", "Central station monitored", "Direct fire department tie-in"]) if has_fire_alarm else ""
    has_burglar_alarm   = random.random() > 0.3
    burglar_alarm_type  = random.choice(["Local alarm only", "Central station monitored"]) if has_burglar_alarm else ""
    has_security_cameras = random.random() > 0.3
    has_24hr_security   = random.random() > 0.6
    roof_type           = random.choice(["Built-up / tar & gravel", "Modified bitumen", "Single-ply TPO/EPDM", "Metal standing seam", "Asphalt shingles", "Tile"])
    roof_year           = random.randint(max(yr_built, 2000), 2024)
    elec_updated        = random.random() > 0.4
    elec_year           = random.randint(max(yr_built, 1990), 2024) if elec_updated else None
    plumbing_updated    = random.random() > 0.45
    hvac_updated        = random.random() > 0.4
    has_generator       = random.random() > 0.55
    flood_zone          = random.choice(["Zone X (minimal risk)", "Zone AE (high risk)", "Zone VE (coastal)", "Zone X-500 (moderate risk)"])
    flood_coverage      = random.random() > 0.5
    earthquake_zone     = random.choice(["Low", "Moderate", "High"])
    earthquake_coverage = earthquake_zone == "High" or random.random() > 0.7
    prior_loss          = random.random() > 0.65
    prior_loss_desc     = random.choice([
        "Water damage from burst pipe — repaired; plumbing inspected and upgraded.",
        "Roof damage from hailstorm — replaced entire roof.",
        "Vandalism to storefront — replaced windows; enhanced lighting and cameras.",
        "Fire in storage area — cause: electrical; wiring replaced; fire suppression upgraded.",
        "Wind damage to HVAC units — replaced units; added anchor straps.",
    ]) if prior_loss else ""

    filename = OUTPUT_DIR / f"property-risk-questionnaire-{index:02d}.pdf"
    doc  = new_doc(filename)
    story = []

    story.append(Paragraph("ACME INSURANCE GROUP", TITLE))
    story.append(Paragraph("Commercial Property — Risk Questionnaire", SUBTITLE))
    story.append(HRFlowable(width="100%", thickness=1.5, color=colors.HexColor("#0d2b4e")))
    story.append(Spacer(1, 0.08*inch))

    story.append(header_table([
        ("Named Insured",         company),
        ("Occupancy Type",        occupancy),
        ("Property Contact",      contact),
        ("Title",                 title),
        ("Phone",                 fake.phone_number()),
        ("Email",                 fake.company_email()),
        ("Number of Locations",   str(num_locations)),
        ("Owned or Leased",       "Owned" if owned else "Leased"),
        ("Requested Eff. Date",   eff_date.strftime("%m/%d/%Y")),
        ("Date Completed",        date.today().strftime("%m/%d/%Y")),
    ]))
    story.append(Spacer(1, 0.1*inch))

    # Section A
    story.append(Paragraph("A.  BUILDING CHARACTERISTICS  (Primary Location)", SECTION))

    story.append(q("A1", "What is the year of construction of the primary building?"))
    story.append(Paragraph(f"     {yr_built}", A_STYLE))

    story.append(q("A2", "What is the construction class of the primary building?"))
    story.append(Paragraph(f"     {construction}", A_STYLE))

    story.append(q("A3", "How many stories does the primary building have?"))
    story.append(Paragraph(f"     {stories}", A_STYLE))

    story.append(q("A4", "What is the total square footage of the insured premises?"))
    story.append(Paragraph(f"     {sq_ft:,} sq ft", A_STYLE))

    story.append(q("A5", "What are the requested coverage values?"))
    vals = Table(
        [
            [Paragraph("Building Replacement Cost:", A_STYLE), Paragraph(building_val, A_STYLE)],
            [Paragraph("Contents / BPP Value:",       A_STYLE), Paragraph(contents_val, A_STYLE)],
            [Paragraph("Business Income / BI Limit:", A_STYLE), Paragraph(bi_limit or "Not requested", A_STYLE)],
        ],
        colWidths=[2.2*inch, 2.0*inch],
    )
    vals.setStyle(TableStyle([
        ("LEFTPADDING", (0, 0), (-1, -1), 28),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 2),
        ("TOPPADDING", (0, 0), (-1, -1), 2),
    ]))
    story.append(vals)

    story.append(divider())

    # Section B
    story.append(Paragraph("B.  FIRE PROTECTION & LIFE SAFETY", SECTION))

    story.append(q("B1", "Is the building equipped with an automatic fire sprinkler system?"))
    story.append(answer(has_sprinklers))
    if has_sprinklers:
        story.extend(followup("Percentage of building coverage:", f"{sprinkler_pct}%"))
        story.extend(followup("Date of most recent sprinkler inspection:", random_date(1, 0).strftime("%m/%d/%Y")))

    story.append(q("B2", "Is a fire alarm system installed?"))
    story.append(answer(has_fire_alarm))
    if has_fire_alarm:
        story.extend(followup("Alarm type:", fire_alarm_type))
        story.extend(followup("Date of most recent alarm inspection:", random_date(1, 0).strftime("%m/%d/%Y")))

    story.append(q("B3", "Are portable fire extinguishers inspected and tagged annually?"))
    story.append(answer(random.random() > 0.2))

    story.append(q("B4", "Is a kitchen suppression system installed (if applicable — restaurant/food service)?"))
    if "restaurant" in occupancy.lower() or "food" in occupancy.lower():
        story.append(answer(random.random() > 0.15))
        story.extend(followup("Date of most recent kitchen suppression service:", random_date(1, 0).strftime("%m/%d/%Y")))
    else:
        story.append(Paragraph("     N/A — Not applicable to this occupancy.", A_STYLE))

    story.append(divider())

    # Section C
    story.append(Paragraph("C.  SECURITY SYSTEMS", SECTION))

    story.append(q("C1", "Is a burglar alarm / intrusion detection system installed?"))
    story.append(answer(has_burglar_alarm))
    if has_burglar_alarm:
        story.extend(followup("Alarm type:", burglar_alarm_type))

    story.append(q("C2", "Is a closed-circuit television (CCTV) / video surveillance system installed?"))
    story.append(answer(has_security_cameras))
    if has_security_cameras:
        story.extend(followup("Coverage:", random.choice(["Interior only", "Exterior only", "Interior + exterior"])))
        story.extend(followup("Video retention period:", random.choice(["7 days", "14 days", "30 days", "90 days"])))

    story.append(q("C3", "Is 24-hour on-site security personnel employed?"))
    story.append(answer(has_24hr_security))

    story.append(divider())

    # Section D
    story.append(Paragraph("D.  BUILDING SYSTEMS & MAINTENANCE", SECTION))

    story.append(q("D1", "What type of roofing material is on the primary building?"))
    story.append(Paragraph(f"     {roof_type}  (Year installed/replaced: {roof_year})", A_STYLE))

    story.append(q("D2", "Has the electrical system been updated within the past 20 years?"))
    story.append(answer(elec_updated))
    if elec_updated and elec_year:
        story.extend(followup("Year of electrical update:", str(elec_year)))

    story.append(q("D3", "Has the plumbing been updated within the past 20 years?"))
    story.append(answer(plumbing_updated))

    story.append(q("D4", "Has the HVAC system been serviced or replaced within the past 5 years?"))
    story.append(answer(hvac_updated))

    story.append(q("D5", "Is a standby generator installed on the premises?"))
    story.append(answer(has_generator))
    if has_generator:
        story.extend(followup("Generator type:", random.choice(["Natural gas", "Diesel", "Propane"])))
        story.extend(followup("Capacity:", random.choice(["20 kW", "50 kW", "100 kW", "250 kW", "500 kW"])))

    story.append(divider())

    # Section E
    story.append(Paragraph("E.  NATURAL HAZARD EXPOSURE", SECTION))

    story.append(q("E1", "In what FEMA flood zone is the primary location situated?"))
    story.append(Paragraph(f"     {flood_zone}", A_STYLE))

    story.append(q("E2", "Is flood insurance currently in force (NFIP or private)?"))
    story.append(answer(flood_coverage))

    story.append(q("E3", "What is the seismic / earthquake hazard zone for the primary location?"))
    story.append(Paragraph(f"     {earthquake_zone} seismic hazard zone", A_STYLE))

    story.append(q("E4", "Is earthquake coverage requested?"))
    story.append(answer(earthquake_coverage))

    story.append(divider())

    # Section F
    story.append(Paragraph("F.  LOSS HISTORY", SECTION))

    story.append(q("F1", "Has the organization experienced any property losses exceeding $10,000 in the past five (5) years?"))
    story.append(answer(prior_loss))
    if prior_loss:
        story.extend(followup("Date of loss:", random_date(5, 0).strftime("%m/%d/%Y")))
        story.extend(followup("Total incurred:", f"${random.randint(10, 500) * 1000:,}"))
        story.extend(followup("Description and remediation:", ""))
        story.append(narrative(prior_loss_desc))

    story.append(q("F2", "Has property insurance been cancelled or non-renewed in the past three (3) years?"))
    story.append(answer(False))

    story.append(Spacer(1, 0.1*inch))
    story.append(Paragraph("ATTESTATION & SIGNATURE", SECTION))
    story.append(Spacer(1, 0.04*inch))
    story.append(Paragraph(
        "The undersigned declares that the information provided is true and complete to the best of "
        "their knowledge. Any material changes to the described property or operations will be "
        "reported to the insurer promptly.",
        A_STYLE,
    ))
    story.append(Spacer(1, 0.08*inch))
    story.append(header_table([
        ("Signature",    ""),
        ("Date",         date.today().strftime("%m/%d/%Y")),
        ("Printed Name", contact),
        ("Title",        title),
    ]))
    story.append(Spacer(1, 0.08*inch))
    story.append(Paragraph(
        "FOR UNDERWRITER USE ONLY — Inspected: ☐ Yes  ☐ No   Inspector: ____________   "
        "Date: __________   Risk Grade: ____   Decision: ☐ Bind  ☐ Refer  ☐ Decline",
        SMALL,
    ))

    doc.build(story)
    return filename


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main():
    count = 3  # files per questionnaire type

    print(f"Generating questionnaire PDFs in: {OUTPUT_DIR}")
    for i in range(count):
        f = generate_cyber_questionnaire(i)
        print(f"  [cyber]     {f.name}")
    for i in range(count):
        f = generate_wc_questionnaire(i)
        print(f"  [wc safety] {f.name}")
    for i in range(count):
        f = generate_do_questionnaire(i)
        print(f"  [D&O]       {f.name}")
    for i in range(count):
        f = generate_property_questionnaire(i)
        print(f"  [property]  {f.name}")

    print(f"\nDone. {count * 4} PDFs generated.")


if __name__ == "__main__":
    main()
