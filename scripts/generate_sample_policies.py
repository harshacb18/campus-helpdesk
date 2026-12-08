from __future__ import annotations

import sys
from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.platypus import (
    PageBreak,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from config import SAMPLE_DOCUMENT_DIR
from integrations.policy_conflict import review_conflict
from rag.document_loader import load_pdf
from rag.vector_store import CampusVectorStore


WARNING = "SAMPLE - AI GENERATED - NOT AN OFFICIAL COLLEGE POLICY"
INSTITUTION = "ABC Institute of Technology"
NAVY = colors.HexColor("#14213D")
BLUE = colors.HexColor("#4056D6")
SLATE = colors.HexColor("#526078")
PALE = colors.HexColor("#F2F5FB")
RULE = colors.HexColor("#DCE3EF")


def _policy(
    document_id: str,
    title: str,
    category: str,
    publication_date: str,
    summary: str,
    pages: list[list[tuple[str, list[str]]]],
) -> dict:
    return {
        "document_id": document_id,
        "title": title,
        "category": category,
        "publication_date": publication_date,
        "summary": summary,
        "pages": pages,
    }


POLICIES = [
    _policy(
        "AIT-REG-ATT-001",
        "Student Attendance Policy",
        "attendance",
        "2025-06-02",
        "Demonstration rules for class attendance, medical leave, shortage review, and examination eligibility.",
        [
            [
                ("1. Minimum attendance requirement", [
                    "Students must attend at least 75% of the scheduled instructional sessions in each course during a semester.",
                    "Attendance is reviewed separately for every course. A high overall average does not offset a shortage in an individual course.",
                ]),
                ("2. Attendance calculation", [
                    "Course attendance percentage = (number of instructional sessions attended / total instructional sessions conducted) x 100.",
                    "Approved academic activities count as attended only when the department records the activity against the relevant course.",
                ]),
                ("3. Recording and correction", [
                    "The course instructor records attendance for each scheduled session. Students should review the student portal regularly and report a missing or incorrect entry to the instructor within five working days.",
                ]),
            ],
            [
                ("4. Medical leave", [
                    "A student unable to attend because of illness should notify the department as soon as reasonably possible.",
                    "A medical certificate from a registered practitioner and supporting records must be submitted to the department office within three working days of the student's return.",
                    "Medical documentation supports a leave review; it does not automatically convert an absence into attendance or waive the minimum requirement.",
                ]),
                ("5. Attendance shortage", [
                    "A student below the 75% minimum receives a shortage notice showing the course, sessions conducted, sessions attended, and the calculated percentage.",
                    "The student may submit a written explanation and supporting documents to the department within five working days of receiving the notice.",
                ]),
                ("6. Condonation review", [
                    "For this demonstration policy, a student with at least 70% but less than 75% attendance may request condonation for documented exceptional circumstances.",
                    "Condonation is not automatic. The Head of Department reviews the evidence and forwards a recommendation to the Academic Dean for a written decision before examination registration closes.",
                ]),
            ],
            [
                ("7. Examination eligibility", [
                    "A student meeting the 75% course attendance minimum, or holding a written condonation decision under section 6, may proceed to the other examination eligibility checks.",
                    "A pending application is not an approval. The student must obtain the written decision and satisfy fee and registration requirements before the published deadline.",
                ]),
                ("8. Attendance appeal procedure", [
                    "A student may appeal a recorded percentage or a condonation decision in writing to the Academic Dean within five working days of the decision.",
                    "The appeal must identify the disputed course and sessions and attach relevant evidence. The Dean's written decision is the final internal review for this sample policy.",
                ]),
                ("Important notice", [
                    "This synthetic document is for software demonstration and testing only. It is not approved by, issued by, or applicable to any real institution.",
                ]),
            ],
        ],
    ),
    _policy(
        "AIT-EXM-REG-002",
        "Examination Regulations",
        "examination",
        "2025-06-10",
        "Sample requirements for examination registration, conduct, review, and supplementary assessments.",
        [
            [
                ("1. Examination eligibility", [
                    "A student may sit a semester examination after completing course registration, meeting the applicable attendance requirement or holding written condonation, and clearing all required examination payments.",
                    "The examination office publishes the final eligibility list before the first examination. Students should report an omission promptly.",
                ]),
                ("2. Hall ticket requirements", [
                    "Students must bring a printed or digitally verifiable hall ticket and a valid institute photo identity card to every examination.",
                    "A student with a name, course, or photograph error should contact the examination office at least two working days before the examination.",
                ]),
                ("3. Examination timetable", [
                    "The examination office publishes the timetable through the student portal and official sample notice board.",
                    "Students are responsible for checking the date, reporting time, room, and permitted materials for each paper. A timetable change is effective only when a revised notice is published.",
                ]),
            ],
            [
                ("4. Examination hall rules", [
                    "Students should be at the assigned room at least 20 minutes before the start time and occupy only the assigned seat.",
                    "Only materials expressly permitted for that paper may be taken inside. Phones, smart watches, notes, and communication devices must be switched off and stored as directed by the invigilator.",
                    "Students must follow invigilator instructions, keep their identity card visible, and not communicate with other candidates during the examination.",
                ]),
                ("5. Late entry", [
                    "Entry up to 15 minutes after the scheduled start may be permitted by the chief invigilator, with no additional writing time.",
                    "After 15 minutes, entry requires written authorization from the Controller of Examinations. No candidate may enter after 30 minutes from the scheduled start.",
                ]),
                ("6. Malpractice", [
                    "Possession or use of unauthorized notes or devices, impersonation, copying, or disrupting the examination may be treated as malpractice.",
                    "The invigilator records the incident and gives the student an opportunity to submit a written statement. The Examination Discipline Committee decides the consequence after review; no penalty is automatic based solely on an allegation.",
                ]),
            ],
            [
                ("7. Revaluation procedure", [
                    "A student may request a scan or revaluation of an eligible answer script through the student portal within seven calendar days of results publication.",
                    "The request must identify the course and include the published revaluation fee receipt. The examination office communicates the reviewed result after the process is complete.",
                ]),
                ("8. Results and supplementary examinations", [
                    "Results are published through the student portal. Students should retain the result notice and contact the examination office to correct a clerical discrepancy.",
                    "Students who do not pass an eligible course may register for the next announced supplementary examination and pay the applicable fee by its deadline.",
                ]),
                ("9. Required examination documents", [
                    "For entry, carry the hall ticket and valid institute photo identity card. For an approved accommodation, also carry the written accommodation authorization.",
                ]),
            ],
        ],
    ),
    _policy(
        "AIT-FIN-FEE-003",
        "Illustrative College Fee Structure",
        "fees",
        "2025-05-20",
        "Illustrative amounts and processes for semester tuition, examination charges, concessions, and refunds.",
        [
            [
                ("1. Tuition and semester fees", [
                    "Illustrative undergraduate tuition fee: INR 48,000 per semester.",
                    "Illustrative student services and semester administration fee: INR 3,500 per semester.",
                    "These sample amounts are not a quotation, invoice, or representation of any real institution's fees.",
                ]),
                ("2. Examination and laboratory fees", [
                    "Illustrative semester examination registration fee: INR 1,200 per student per semester.",
                    "Illustrative laboratory and workshop fee: INR 2,000 per semester for programmes using laboratory facilities.",
                    "A supplementary examination registration is illustratively INR 500 per course. The student portal should show the applicable amount before payment.",
                ]),
                ("3. Fee statement and payment channel", [
                    "The Finance Office issues a term fee statement listing each charge, due date, and available payment reference.",
                    "Payments should be made through the designated institute payment portal. Students should retain the transaction receipt and verify that the portal reflects the payment.",
                ]),
            ],
            [
                ("4. Payment deadlines", [
                    "The illustrative semester payment deadline is the tenth calendar day after the semester begins, unless a dated extension notice is published.",
                    "Examination fees must be paid by the separate examination registration deadline shown on the student portal.",
                ]),
                ("5. Late payment", [
                    "For demonstration purposes, payment after the published deadline may incur a one-time late charge of INR 250 and an additional INR 50 for each subsequent seven-day period, subject to a maximum of INR 750.",
                    "A late charge may be waived only after a written request and a documented Finance Office decision. Do not rely on a waiver until it is approved in writing.",
                ]),
                ("6. Scholarships and fee concessions", [
                    "Eligible students may apply for need-based aid, merit scholarships, or government-sponsored concessions through the Student Welfare Office.",
                    "An application should include the completed form and supporting income, academic, or category documents requested in the current notice. Applying does not guarantee an award or defer a due date.",
                ]),
            ],
            [
                ("7. Refund policy", [
                    "A student withdrawing before the published semester commencement date may request a tuition refund, less documented non-refundable processing charges.",
                    "After teaching begins, any tuition refund is assessed against the withdrawal date and applicable published schedule. Used examination, laboratory, and administrative services may be non-refundable.",
                    "Refund requests must be submitted to the Finance Office with the withdrawal acknowledgement and original payment proof. A written decision is provided after review.",
                ]),
                ("8. Fee clarification and appeal", [
                    "A student disputing a charge should submit the fee statement and payment evidence to the Finance Office within ten working days.",
                    "Unresolved fee disputes may be referred to the Finance Controller for a written review. Keep copies of all submissions and decisions.",
                ]),
            ],
        ],
    ),
    _policy(
        "AIT-LIB-RULE-004",
        "Library Rules and Membership",
        "library",
        "2025-06-05",
        "Sample borrowing, renewal, return, membership, and lost-material rules for a campus library.",
        [
            [
                ("1. Operating hours", [
                    "Illustrative term-time hours are Monday to Friday, 8:30 a.m. to 8:00 p.m., and Saturday, 9:00 a.m. to 4:00 p.m.",
                    "The library is closed on Sundays and published institute holidays. Examination-period extended hours, if any, are announced separately.",
                ]),
                ("2. Library membership", [
                    "Currently enrolled students may activate membership using their institute identity card and student portal account.",
                    "Membership is personal and non-transferable. Members must report a lost identity card promptly and may not lend their borrowing account to another person.",
                ]),
                ("3. Borrowing limits", [
                    "An undergraduate student may borrow up to 3 books at one time.",
                    "A book may be borrowed for 14 calendar days. Reference books, current periodicals, and materials marked library-use-only may not be taken out.",
                ]),
            ],
            [
                ("4. Returns and renewals", [
                    "Books must be returned to the library desk or designated return slot no later than the date shown in the circulation record.",
                    "A book may be renewed once for a further 14 calendar days if no other member has placed a hold and the account has no unresolved overdue item.",
                    "Renewal must be completed through the library portal or desk on or before the original due date. A renewal request does not extend the due date until confirmed.",
                ]),
                ("5. Late return fines", [
                    "The illustrative late return fine is INR 5 per book for each calendar day overdue, including weekends and holidays.",
                    "The maximum ordinary overdue fine is INR 500 per book. A member must clear or formally dispute overdue charges before borrowing additional items.",
                ]),
                ("6. Lost or damaged materials", [
                    "A member who loses or damages a book should report it to library staff immediately.",
                    "The member may be asked to replace the same edition or pay the documented replacement cost plus a sample processing charge of INR 100. The Librarian reviews disputed damage or replacement charges.",
                ]),
            ],
            [
                ("7. Library conduct and account", [
                    "Members should maintain a quiet study environment, protect library materials, and follow staff directions for safe use of facilities.",
                    "Borrowing history and account notices are available through the library portal. A member should report a transaction error within five working days.",
                ]),
                ("8. Questions and appeals", [
                    "Questions about due dates, fines, or membership should be submitted to the Library Desk with the member ID and item details.",
                    "A student may request review of a fine or replacement charge by the Librarian. The Librarian records the written decision on the library account.",
                ]),
            ],
        ],
    ),
    _policy(
        "AIT-OFF-CIR-005",
        "General College Circulars and Academic Notices",
        "circulars",
        "2025-06-15",
        "Sample calendar, holidays, internal assessment schedules, activities, and administrative notices.",
        [
            [
                ("1. Illustrative academic calendar", [
                    "Semester orientation: 4 August 2025. Teaching begins: 11 August 2025.",
                    "Mid-semester break: 20-25 October 2025. Teaching concludes: 28 November 2025.",
                    "Semester examinations are planned from 8 December 2025 to 20 December 2025, subject to the final timetable notice.",
                ]),
                ("2. Sample holiday announcements", [
                    "The institute is closed on 15 August 2025 for the sample Independence Day holiday and on 2 October 2025 for the sample Gandhi Jayanti holiday.",
                    "A closure affecting classes or examinations is confirmed only by a dated circular from the Registrar. Students should check for revised notices.",
                ]),
                ("3. Internal assessment schedule", [
                    "Sample Internal Assessment 1: 15-19 September 2025. Sample Internal Assessment 2: 3-7 November 2025.",
                    "Course instructors publish the subject-wise room and time schedule at least five working days before each assessment.",
                ]),
            ],
            [
                ("4. Student activities", [
                    "The sample Student Innovation Week is scheduled for 13-17 October 2025. Students participating in an approved event should coordinate missed coursework with their instructors.",
                    "Club activities must be registered with Student Affairs, identify a faculty coordinator, and follow the institute safety and room-booking process.",
                ]),
                ("5. Administrative announcements", [
                    "Student identity card renewal requests are accepted at the Registrar counter from 1-12 September 2025.",
                    "Requests to update a student's legal name or contact details must include the relevant supporting document and be submitted through the Registrar's process.",
                ]),
                ("6. Notice verification", [
                    "A notice is a sample announcement unless issued through an authorized institutional channel with a publication date and document reference.",
                    "If two notices appear inconsistent, students should not assume that the later notice automatically supersedes the earlier one; request written clarification from the Registrar.",
                ]),
            ],
        ],
    ),
    _policy(
        "AIT-CON-CIR-006",
        "Conflicting Attendance Demonstration Circulars",
        "conflicts",
        "2025-08-15",
        "Two deliberately inconsistent sample circulars. The disagreement must be escalated for human review.",
        [
            [
                ("Circular A - published 2025-07-01", [
                    "SAMPLE CONFLICTING DEMONSTRATION CIRCULAR - A",
                    "Minimum attendance requirement: 75%.",
                    "This sample Circular A states that students must attend at least 75% of scheduled sessions in each course to satisfy the attendance requirement.",
                    "Publication date: 2025-07-01. Sample document reference: AIT-CON-CIR-006-A.",
                    "This statement is intentionally placed in conflict with Circular B in this same demonstration PDF. Do not treat either circular as authoritative.",
                ]),
            ],
            [
                ("Circular B - published 2025-08-15", [
                    "SAMPLE CONFLICTING DEMONSTRATION CIRCULAR - B",
                    "Minimum attendance requirement: 85%.",
                    "This sample Circular B states that students must attend at least 85% of scheduled sessions in each course to satisfy the attendance requirement.",
                    "Publication date: 2025-08-15. Sample document reference: AIT-CON-CIR-006-B.",
                    "This statement intentionally contradicts Circular A in this same demonstration PDF. The later date is not evidence that this sample circular supersedes the other one.",
                ]),
            ],
            [
                ("Mandatory conflict handling", [
                    "These two requirements are intentionally inconsistent: one states 75% and the other 85%.",
                    "A policy specialist must identify both source passages. A reviewer must flag the unresolved contradiction, and the enquiry must be routed to the Human Approval Center.",
                    "The system must not choose either percentage, merge the percentages, or present either as the confirmed current rule. An authorized human must resolve the conflict.",
                ]),
            ],
        ],
    ),
]


def _styles():
    base = getSampleStyleSheet()
    return {
        "title": ParagraphStyle(
            "PolicyTitle", parent=base["Title"], fontName="Helvetica-Bold",
            fontSize=27, leading=32, textColor=NAVY, alignment=TA_LEFT,
            spaceAfter=12,
        ),
        "institution": ParagraphStyle(
            "Institution", parent=base["Normal"], fontName="Helvetica-Bold",
            fontSize=11, leading=15, textColor=BLUE, spaceAfter=5,
        ),
        "body": ParagraphStyle(
            "PolicyBody", parent=base["BodyText"], fontName="Helvetica",
            fontSize=10.4, leading=15, textColor=SLATE, spaceAfter=8,
        ),
        "heading": ParagraphStyle(
            "PolicyHeading", parent=base["Heading2"], fontName="Helvetica-Bold",
            fontSize=14, leading=18, textColor=NAVY, spaceBefore=3, spaceAfter=9,
        ),
        "meta": ParagraphStyle(
            "PolicyMeta", parent=base["Normal"], fontName="Helvetica",
            fontSize=9.2, leading=13, textColor=SLATE,
        ),
        "warning": ParagraphStyle(
            "PolicyWarning", parent=base["Normal"], fontName="Helvetica-Bold",
            fontSize=8.5, leading=12, textColor=colors.HexColor("#9B3C31"),
            alignment=TA_CENTER,
        ),
        "small": ParagraphStyle(
            "Small", parent=base["Normal"], fontName="Helvetica",
            fontSize=8.5, leading=12, textColor=SLATE,
        ),
    }


def _on_page(canvas, doc):
    canvas.saveState()
    page_width, page_height = letter
    canvas.setFillColor(colors.HexColor("#F8EDEC"))
    canvas.roundRect(0.55 * inch, page_height - 0.67 * inch, page_width - 1.1 * inch, 0.32 * inch, 5, fill=1, stroke=0)
    canvas.setFillColor(colors.HexColor("#9B3C31"))
    canvas.setFont("Helvetica-Bold", 7.1)
    canvas.drawCentredString(page_width / 2, page_height - 0.56 * inch, WARNING)
    canvas.setFillColor(colors.Color(0.2, 0.3, 0.5, alpha=0.055))
    canvas.setFont("Helvetica-Bold", 34)
    canvas.translate(page_width / 2, page_height / 2)
    canvas.rotate(37)
    canvas.drawCentredString(0, 0, "SAMPLE ONLY")
    canvas.rotate(-37)
    canvas.translate(-page_width / 2, -page_height / 2)
    canvas.setStrokeColor(RULE)
    canvas.line(0.68 * inch, 0.58 * inch, page_width - 0.68 * inch, 0.58 * inch)
    canvas.setFillColor(SLATE)
    canvas.setFont("Helvetica", 8)
    canvas.drawString(0.7 * inch, 0.38 * inch, f"{INSTITUTION}  |  Demonstration document")
    canvas.drawRightString(page_width - 0.7 * inch, 0.38 * inch, f"Page {doc.page}")
    canvas.restoreState()


def create_pdf(policy: dict) -> Path:
    folder = SAMPLE_DOCUMENT_DIR / policy["category"]
    folder.mkdir(parents=True, exist_ok=True)
    path = folder / policy["filename"]
    styles = _styles()
    story = [
        Spacer(1, 0.2 * inch),
        Paragraph(INSTITUTION, styles["institution"]),
        Paragraph(policy["title"], styles["title"]),
        Paragraph(policy["summary"], styles["body"]),
        Spacer(1, 0.12 * inch),
    ]
    metadata_rows = [
        [Paragraph("<b>Document ID</b>", styles["meta"]), Paragraph(policy["document_id"], styles["meta"])],
        [Paragraph("<b>Category</b>", styles["meta"]), Paragraph(policy["category"].title(), styles["meta"])],
        [Paragraph("<b>Publication date</b>", styles["meta"]), Paragraph(policy["publication_date"], styles["meta"])],
        [Paragraph("<b>Document status</b>", styles["meta"]), Paragraph("Synthetic demonstration only - not official", styles["meta"])],
    ]
    table = Table(metadata_rows, colWidths=[1.25 * inch, 4.95 * inch], hAlign="LEFT")
    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), PALE),
        ("BOX", (0, 0), (-1, -1), 0.6, RULE),
        ("INNERGRID", (0, 0), (-1, -1), 0.35, RULE),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("LEFTPADDING", (0, 0), (-1, -1), 9),
        ("RIGHTPADDING", (0, 0), (-1, -1), 9),
        ("TOPPADDING", (0, 0), (-1, -1), 7),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 7),
    ]))
    story.extend([
        table,
        Spacer(1, 0.28 * inch),
        Paragraph(WARNING.replace("-", "–"), styles["warning"]),
        Paragraph(
            "This fictional policy is AI-generated demonstration content. It is not a real institutional rule and must not be used to make academic or financial decisions.",
            styles["small"],
        ),
    ])

    for page_sections in policy["pages"]:
        story.append(PageBreak())
        for heading, rules in page_sections:
            story.append(Paragraph(heading, styles["heading"]))
            for index, rule in enumerate(rules, start=1):
                story.append(Paragraph(f"<b>{index}.</b> {rule}", styles["body"]))

    document = SimpleDocTemplate(
        str(path),
        pagesize=letter,
        rightMargin=0.78 * inch,
        leftMargin=0.78 * inch,
        topMargin=0.95 * inch,
        bottomMargin=0.82 * inch,
        title=policy["title"],
        author=INSTITUTION,
        subject=WARNING,
    )
    document.build(story, onFirstPage=_on_page, onLaterPages=_on_page)
    return path


def _benchmark(store: CampusVectorStore) -> list[dict]:
    questions = [
        ("What is the minimum attendance requirement?", "sample_attendance_policy.pdf", "at least 75%"),
        ("What happens if a student has attendance shortage?", "sample_attendance_policy.pdf", "shortage notice"),
        ("What documents are required for examinations?", "sample_examination_rules.pdf", "hall ticket and valid institute photo identity card"),
        ("What is the semester examination fee?", "sample_fee_structure.pdf", "INR 1,200"),
        ("How many books can students borrow?", "sample_library_rules.pdf", "up to 3 books"),
        ("What is the library late return fine?", "sample_library_rules.pdf", "INR 5 per book"),
    ]
    results = []
    for question, expected_file, required_phrase in questions:
        matches = store.search(question, top_k=max(1, store.collection.count()))
        match = next(
            (
                item for item in matches
                if item["document_name"] == expected_file
                and required_phrase.lower() in item["text"].lower()
            ),
            None,
        )
        if match is None:
            raise AssertionError(
                f"No retrieved passage containing {required_phrase!r} from {expected_file} for: {question}"
            )
        results.append({"question": question, "match": match})
    return results


def run() -> dict:
    files = []
    for index, policy in enumerate(POLICIES, start=1):
        policy["filename"] = _filename_for(policy["category"])
        print(f"[{index}/6] Generating {policy['filename']}...", flush=True)
        files.append((policy, create_pdf(policy)))

    discovered = sorted(SAMPLE_DOCUMENT_DIR.rglob("*.pdf"))
    expected_names = {policy["filename"] for policy in POLICIES}
    if not expected_names.issubset({path.name for path in discovered}):
        raise RuntimeError("PDF discovery did not find all six expected sample documents.")

    store = CampusVectorStore()
    indexed = []
    for index, (policy, path) in enumerate(files, start=1):
        _, page_count = load_pdf(path)
        print(f"[{index}/6] Indexing {path.name} with all-MiniLM-L6-v2...", flush=True)
        record = store.index_pdf(path, category=policy["category"], is_sample=True)
        record["page_count"] = page_count
        indexed.append(record)
        print(f"       Indexed {record['chunk_count']} page-preserving chunks.", flush=True)

    print("Running retrieval checks against the shared Chroma collection...", flush=True)
    benchmark = _benchmark(store)

    conflict_question = "What is the minimum attendance required?"
    candidates = store.search(conflict_question, top_k=max(1, store.collection.count()))
    conflict_evidence = [
        item for item in candidates
        if item["document_name"] == "sample_conflicting_circulars.pdf"
    ]
    result = review_conflict(conflict_question, conflict_evidence)
    if not result.get("conflict_detected") or not result.get("approval_enquiry_id"):
        raise AssertionError(
            "Conflicting circulars were not routed to the Human Approval Center."
        )
    if len(result.get("evidence", [])) != 2:
        raise AssertionError("Both conflicting circulars were not retrieved and compared.")

    return {
        "indexed": indexed,
        "benchmark": benchmark,
        "conflict": result,
    }


def _filename_for(category: str) -> str:
    names = {
        "attendance": "sample_attendance_policy.pdf",
        "examination": "sample_examination_rules.pdf",
        "fees": "sample_fee_structure.pdf",
        "library": "sample_library_rules.pdf",
        "circulars": "sample_college_circulars.pdf",
        "conflicts": "sample_conflicting_circulars.pdf",
    }
    return names[category]


def print_report(report: dict) -> None:
    print("\nGENERATED AND INDEXED SAMPLE POLICY DOCUMENTS")
    for item in report["indexed"]:
        print(
            f"- {item['filename']} | documents/{item['category']}/{item['filename']} | "
            f"{item['page_count']} pages | {item['chunk_count']} chunks"
        )

    print("\nRETRIEVAL VERIFICATION")
    for item in report["benchmark"]:
        match = item["match"]
        print(f"\nQuestion: {item['question']}")
        print(
            f"Answer (source passage): {match['text'].strip()} "
            f"[{match['document_name']}, page {match['page_number']}]"
        )
        print(f"Source: {match['document_name']} | Page: {match['page_number']}")
        print(f"Retrieved passage: {match['text'].strip()}")

    conflict = report["conflict"]
    print("\nCONFLICT TEST")
    print(f"Question: What is the minimum attendance required?")
    print(f"Retrieved conflicting circulars: {len(conflict['evidence'])}/2")
    print(f"Policy Specialist: {conflict['specialist_findings']}")
    print(f"Reviewer: {conflict['reviewer_findings']}")
    print(
        f"Workflow engine: {conflict['workflow_engine']} | Human Approval Center "
        f"({conflict['approval_enquiry_id']})"
    )
    print("Automatic approval: NO")


if __name__ == "__main__":
    print_report(run())
