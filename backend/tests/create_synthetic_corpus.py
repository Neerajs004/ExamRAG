import os
import fitz  # PyMuPDF


def create_pdf(filepath: str, pages_content: list):
    """Helper to generate a clean PDF document with PyMuPDF."""
    doc = fitz.open()
    for page_num, text in enumerate(pages_content, start=1):
        page = doc.new_page(width=595, height=842)
        # Position text neatly on page
        rect = fitz.Rect(50, 50, 545, 792)
        page.insert_textbox(rect, text, fontsize=11, fontname="helv")
    
    os.makedirs(os.path.dirname(filepath), exist_ok=True)
    doc.save(filepath)
    doc.close()
    return filepath


def generate_synthetic_corpus(output_dir: str = None) -> dict:
    """Generate 5 synthetic government exam PDFs for multi-doc evaluation benchmarking.
    
    Note: Clearly labeled as synthetic test documents for evaluation benchmarking.
    """
    if output_dir is None:
        base_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
        output_dir = os.path.join(base_dir, "evaluation", "datasets", "synthetic_corpus")

    os.makedirs(output_dir, exist_ok=True)

    # Document 1: RRB JE 2026
    rrb_pages = [
        """[SYNTHETIC EVALUATION DOCUMENT: RRB JE 2026]
GOVERNMENT OF INDIA - MINISTRY OF RAILWAYS
RAILWAY RECRUITMENT BOARDS (RRB)
CENTRALIZED EMPLOYMENT NOTICE (CEN) No. 03/2026

1. IMPORTANT DATES & DEADLINES
Opening Date of Online Application: 01.09.2026
Closing Date for Submission of Application: 30.09.2026
Computer Based Test (CBT-1) Dates: November 2026
Applications are invited from eligible Indian citizens for Junior Engineer (JE) posts across 21 RRB zones.""",

        """[SYNTHETIC EVALUATION DOCUMENT: RRB JE 2026]
2. VACANCIES & POST DISTRIBUTION
Total Advertised Vacancies: 7,951 posts in Railway Recruitment Boards.
Post Names: Junior Engineer (Civil), Junior Engineer (Electrical), Junior Engineer (Mechanical).

3. ELIGIBILITY CRITERIA
3.1 AGE LIMIT (as on 01.01.2026)
Minimum Age: 18 years.
Maximum Age: 33 years.
Upper Age Relaxation: SC/ST - 5 years, OBC-NCL - 3 years, PwBD - 10 years.

3.2 EDUCATIONAL QUALIFICATION
Three years Diploma in Civil / Mechanical / Electrical / Electronics Engineering or B.E./B.Tech in relevant branch.""",

        """[SYNTHETIC EVALUATION DOCUMENT: RRB JE 2026]
4. APPLICATION FEE & PAYMENT MODE
For General / OBC Male Candidates: Rs. 500/- (Rs. 400 refunded after appearing in CBT-1).
For SC / ST / Ex-Servicemen / Female / EWS Candidates: Rs. 250/- (Rs. 250 refunded after CBT-1).

5. SELECTION PROCESS & EXAMINATION PATTERN
The recruitment process involves CBT-1, CBT-2, Document Verification (DV), and Medical Examination.
CBT-1 consists of 100 Objective Type Questions (90 Minutes duration).
Negative Marking: 1/3rd mark deducted for each wrong answer.""",

        """[SYNTHETIC EVALUATION DOCUMENT: RRB JE 2026]
6. PAY SCALE & SALARY
Initial Pay: Level-6 of 7th CPC Pay Matrix.
Starting Basic Pay: Rs. 35,400/- per month plus DA, HRA, and Transport Allowances.

7. MEDICAL STANDARDS
Candidates must meet Executive Technical Medical Standard A-3 or B-1. Distance vision 6/9, 6/12 with or without glasses.""",

        """[SYNTHETIC EVALUATION DOCUMENT: RRB JE 2026]
8. HOW TO APPLY & REQUIRED DOCUMENTS
Apply online via official RRB zonal websites (e.g. rrbbhopal.gov.in, rrbchennai.gov.in).
Required documents: Color photograph (JPEG 20-50KB), Signature (10-20KB), Matriculation certificate for DOB proof, Caste Certificate (SC/ST/OBC format)."""
    ]

    # Document 2: SSC CGL 2026
    ssc_pages = [
        """[SYNTHETIC EVALUATION DOCUMENT: SSC CGL 2026]
STAFF SELECTION COMMISSION (SSC)
COMBINED GRADUATE LEVEL EXAMINATION (CGL) 2026
NOTICE No. SSC-CGL/01/2026

1. IMPORTANT DATES
Online Application Window: 15.06.2026 to 15.07.2026
Tier-I Computer Based Exam: September 2026
Tier-II Examination: December 2026""",

        """[SYNTHETIC EVALUATION DOCUMENT: SSC CGL 2026]
2. VACANCIES & POST DETAILS
Total Advertised Vacancies: 14,000 Group B and Group C posts.
Posts include: Assistant Section Officer (ASO), Income Tax Inspector, Central Excise Inspector, Assistant Enforcement Officer, Executive Assistant.

3. AGE LIMIT & RELAXATION (as on 01.08.2026)
Minimum Age: 18 years.
Maximum Age: 32 years (varies by post: 18-27 years for Auditor, 20-30 years for ASO, 18-32 years for JSO).
Upper Age Relaxation: SC/ST - 5 years, OBC - 3 years.""",

        """[SYNTHETIC EVALUATION DOCUMENT: SSC CGL 2026]
4. ESSENTIAL EDUCATIONAL QUALIFICATION
Bachelor's Degree in any discipline from a recognized University or equivalent.
For Junior Statistical Officer (JSO): Bachelor's Degree with 60% Marks in Mathematics at 12th standard level.

5. APPLICATION FEE
Fee payable: Rs. 100/- for General/OBC male candidates.
Exempted from fee: Women candidates and candidates belonging to SC, ST, PwBD, and Ex-Servicemen.""",

        """[SYNTHETIC EVALUATION DOCUMENT: SSC CGL 2026]
6. SCHEME OF EXAMINATION (Tier-I & Tier-II)
Tier-I: 100 Questions (General Intelligence, General Awareness, Quantitative Aptitude, English Comprehension). Total 200 marks, Duration: 60 minutes.
Tier-II: Paper-I (Mathematical Abilities, Reasoning, English, General Awareness, Computer Knowledge) + Data Entry Speed Test (DEST).
Pay Level: Level-7 (Rs. 44,900 to Rs. 1,42,400) for Inspector posts."""
    ]

    # Document 3: Banking IBPS PO 2026
    ibps_pages = [
        """[SYNTHETIC EVALUATION DOCUMENT: IBPS PO 2026]
INSTITUTE OF BANKING PERSONNEL SELECTION (IBPS)
COMMON RECRUITMENT PROCESS FOR PROBATIONARY OFFICERS (CRP PO/MT-XVI)

1. IMPORTANT TIMELINE
Registration Dates: 01.08.2026 to 21.08.2026
Preliminary Online Exam: October 2026
Main Online Exam: November 2026
Interview Phase: January/February 2027""",

        """[SYNTHETIC EVALUATION DOCUMENT: IBPS PO 2026]
2. VACANCIES & PARTICIPATING BANKS
Total Vacancies: 4,455 Probationary Officer / Management Trainee posts across 11 Public Sector Banks (Bank of Baroda, Punjab National Bank, Canara Bank, etc.).

3. AGE ELIGIBILITY (as on 01.08.2026)
Minimum Age: 20 years.
Maximum Age: 30 years (Candidate must have been born not earlier than 02.08.1996 and not later than 01.08.2006).
Age Relaxation: SC/ST - 5 years, OBC (Non-Creamy Layer) - 3 years, PwBD - 10 years.""",

        """[SYNTHETIC EVALUATION DOCUMENT: IBPS PO 2026]
4. EDUCATIONAL QUALIFICATION
Degree (Graduation) in any discipline from a University recognized by the Govt. Of India.
Valid Marksheet / Degree Certificate indicating percentage of marks obtained in Graduation must be produced during registration.

5. APPLICATION FEES / INTIMATION CHARGES
Rs. 175/- (inclusive of GST) for SC/ST/PWBD candidates.
Rs. 850/- (inclusive of GST) for all other candidates.""",

        """[SYNTHETIC EVALUATION DOCUMENT: IBPS PO 2026]
6. SELECTION PROCEDURE
Three Tier Selection: Preliminary Exam (100 Marks, 60 Minutes) -> Main Exam (200 Marks Objective + 25 Marks Descriptive English) -> Personal Interview (100 Marks).
Pay Scale: Basic pay of Rs. 36,000/- in scale Rs. 36000-1490/7-46430-1740/2-49910-1990/7-63840."""
    ]

    # Document 4: UPSC Civil Services 2026
    upsc_pages = [
        """[SYNTHETIC EVALUATION DOCUMENT: UPSC CSE 2026]
UNION PUBLIC SERVICE COMMISSION (UPSC)
CIVIL SERVICES EXAMINATION (CSE) 2026
EXAM NOTICE No. 05/2026-CSP

1. CALENDAR OF EVENTS
Last Date for Receipt of Applications: 05.03.2026
Preliminary Examination Date: 24.05.2026
Main Examination Date: September 2026""",

        """[SYNTHETIC EVALUATION DOCUMENT: UPSC CSE 2026]
2. NUMBER OF VACANCIES & SERVICES
Total Expected Vacancies: 1,056 posts including 40 vacancies reserved for Persons with Benchmark Disabilities.
Services included: Indian Administrative Service (IAS), Indian Foreign Service (IFS), Indian Police Service (IPS), Indian Revenue Service (IRS).

3. AGE LIMITS & NUMBER OF ATTEMPTS (as on 01.08.2026)
Minimum Age: 21 years.
Maximum Age: 32 years (Candidate must not have been born prior to 2nd August 1994).
Attempts Limit: General/EWS - 6 attempts, OBC - 9 attempts, SC/ST - Unlimited attempts up to age limit.""",

        """[SYNTHETIC EVALUATION DOCUMENT: UPSC CSE 2026]
4. EDUCATIONAL QUALIFICATION
Candidate must hold a Graduate Degree of any recognized University incorporated by an Act of the Parliament or State Legislature.

5. EXAMINATION FEE
Candidates applying for Civil Services (Prelims) Exam are required to pay a fee of Rs. 100/-.
Female / SC / ST / Persons with Benchmark Disability candidates are exempted from payment of fee.""",

        """[SYNTHETIC EVALUATION DOCUMENT: UPSC CSE 2026]
6. PLAN OF EXAMINATION
The Civil Services Examination comprises two successive stages:
(i) Civil Services (Preliminary) Examination (Objective Type) for selection of candidates for Main Examination.
(ii) Civil Services (Main) Examination (Written and Interview) for selection of candidates for various Services.
Preliminary Exam: Paper I (General Studies 200 marks) + Paper II (CSAT 200 marks - qualifying 33%)."""
    ]

    # Document 5: ISRO Scientist 2026
    isro_pages = [
        """[SYNTHETIC EVALUATION DOCUMENT: ISRO 2026]
INDIAN SPACE RESEARCH ORGANISATION (ISRO)
CENTRALIZED RECRUITMENT BOARD (ICRB)
ADVERTISEMENT No. ISRO:ICRB:02:2026

1. IMPORTANT DATES
Online Application Starts: 10.10.2026
Closing Date for Application: 31.10.2026
Written Test Date: December 2026""",

        """[SYNTHETIC EVALUATION DOCUMENT: ISRO 2026]
2. VACANCIES & POST CODE
Total Vacancies: 320 Posts.
Post Name: Scientist / Engineer 'SC' (Electronics, Mechanical, Computer Science).

3. AGE LIMIT & PAY LEVEL (as on 31.10.2026)
Maximum Age: 28 years for General candidates.
Upper Age Relaxation: SC/ST - 5 years, OBC - 3 years.
Pay Level: Level-10 of Pay Matrix (Starting Basic Pay: Rs. 56,100/- per month).""",

        """[SYNTHETIC EVALUATION DOCUMENT: ISRO 2026]
4. ESSENTIAL QUALIFICATION
BE / B.Tech or equivalent in Computer Science / Electronics / Mechanical with a minimum first class with an aggregate minimum of 65% marks or CGPA 6.84/10.

5. APPLICATION FEE & SELECTION MODE
Application Fee: Rs. 250/- for all candidates.
Selection Mode: Written Test (80 Objective Questions, 120 Minutes) + Personal Interview (minimum 50% qualifying marks)."""
    ]

    paths = {}
    paths["rrb"] = create_pdf(os.path.join(output_dir, "RRB_JE_Official_Notification_2026.pdf"), rrb_pages)
    paths["ssc"] = create_pdf(os.path.join(output_dir, "SSC_CGL_Recruitment_Notice_2026.pdf"), ssc_pages)
    paths["ibps"] = create_pdf(os.path.join(output_dir, "Banking_IBPS_PO_Notification_2026.pdf"), ibps_pages)
    paths["upsc"] = create_pdf(os.path.join(output_dir, "UPSC_Civil_Services_Notice_2026.pdf"), upsc_pages)
    paths["isro"] = create_pdf(os.path.join(output_dir, "ISRO_Scientist_Recruitment_2026.pdf"), isro_pages)

    print(f"Generated 5 synthetic evaluation documents in: {output_dir}")
    return paths


if __name__ == "__main__":
    generate_synthetic_corpus()
