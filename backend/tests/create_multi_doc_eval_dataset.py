import os
import json
import sys
from qdrant_client import QdrantClient

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from app.rag.ingestion import PDFIngestor
from app.rag.chunking import TextChunker
from tests.create_synthetic_corpus import generate_synthetic_corpus


def build_and_save_multi_doc_dataset():
    """Build multi-document evaluation dataset with 30 questions and explicit ground truth chunk IDs."""
    corpus_paths = generate_synthetic_corpus()
    ingestor = PDFIngestor()
    chunker = TextChunker(chunk_size=250, chunk_overlap=50)

    doc_chunks = {}
    chunk_by_id = {}

    for key, path in corpus_paths.items():
        fname = os.path.basename(path)
        doc_id = f"doc_{key}"
        pages_data, _, _ = ingestor.extract_from_path(path)
        chunks = chunker.chunk_pages(pages_data, document_id=doc_id, document_name=fname)
        doc_chunks[key] = chunks
        for c in chunks:
            chunk_by_id[c.chunk_id] = c

    print("Indexed synthetic documents:")
    for key, chunks in doc_chunks.items():
        print(f"  - {key}: {len(chunks)} chunks")

    # Helper function to find matching chunk_ids containing given keyword
    def find_chunk_ids(key: str, text_snippet: str) -> list:
        found = []
        for c in doc_chunks[key]:
            if text_snippet.lower() in c.text.lower():
                found.append(c.chunk_id)
        return found

    dataset = [
        # RRB JE Questions (numeric, date, eligibility, fee, salary)
        {
            "id": "q001",
            "category": "numeric",
            "question": "What is the maximum age limit for RRB Junior Engineer candidates?",
            "expected_answer": "The maximum age limit is 33 years as on 01.01.2026.",
            "relevant_chunks": find_chunk_ids("rrb", "33 years"),
            "relevant_pages": [2],
            "document": "RRB_JE_Official_Notification_2026.pdf"
        },
        {
            "id": "q002",
            "category": "numeric",
            "question": "What is the minimum age limit to apply for RRB JE?",
            "expected_answer": "The minimum age requirement is 18 years.",
            "relevant_chunks": find_chunk_ids("rrb", "Minimum Age: 18 years"),
            "relevant_pages": [2],
            "document": "RRB_JE_Official_Notification_2026.pdf"
        },
        {
            "id": "q003",
            "category": "eligibility",
            "question": "What is the upper age relaxation for OBC-NCL candidates in RRB JE?",
            "expected_answer": "The upper age relaxation for OBC-NCL is 3 years.",
            "relevant_chunks": find_chunk_ids("rrb", "OBC-NCL - 3 years"),
            "relevant_pages": [2],
            "document": "RRB_JE_Official_Notification_2026.pdf"
        },
        {
            "id": "q004",
            "category": "fee",
            "question": "What is the application fee for General candidates applying for RRB JE?",
            "expected_answer": "The fee for General candidates is Rs. 500.",
            "relevant_chunks": find_chunk_ids("rrb", "Rs. 500"),
            "relevant_pages": [3],
            "document": "RRB_JE_Official_Notification_2026.pdf"
        },
        {
            "id": "q005",
            "category": "date",
            "question": "What is the closing date for RRB JE online applications?",
            "expected_answer": "Closing date for online application submission is 30.09.2026.",
            "relevant_chunks": find_chunk_ids("rrb", "30.09.2026"),
            "relevant_pages": [1],
            "document": "RRB_JE_Official_Notification_2026.pdf"
        },
        {
            "id": "q006",
            "category": "exact_match",
            "question": "What is the starting basic pay for RRB Junior Engineer Level-6?",
            "expected_answer": "Starting basic pay is Rs. 35,400 per month.",
            "relevant_chunks": find_chunk_ids("rrb", "Rs. 35,400"),
            "relevant_pages": [4],
            "document": "RRB_JE_Official_Notification_2026.pdf"
        },

        # SSC CGL Questions
        {
            "id": "q007",
            "category": "numeric",
            "question": "What is the maximum age limit for SSC CGL 2026?",
            "expected_answer": "The maximum age limit is 32 years.",
            "relevant_chunks": find_chunk_ids("ssc", "Maximum Age: 32 years"),
            "relevant_pages": [2],
            "document": "SSC_CGL_Recruitment_Notice_2026.pdf"
        },
        {
            "id": "q008",
            "category": "fee",
            "question": "What is the application fee for General candidates in SSC CGL?",
            "expected_answer": "The fee is Rs. 100 for General/OBC male candidates.",
            "relevant_chunks": find_chunk_ids("ssc", "Rs. 100"),
            "relevant_pages": [3],
            "document": "SSC_CGL_Recruitment_Notice_2026.pdf"
        },
        {
            "id": "q009",
            "category": "eligibility",
            "question": "What is the minimum educational qualification required for SSC CGL?",
            "expected_answer": "Bachelor's Degree in any discipline from a recognized University.",
            "relevant_chunks": find_chunk_ids("ssc", "Bachelor's Degree"),
            "relevant_pages": [3],
            "document": "SSC_CGL_Recruitment_Notice_2026.pdf"
        },
        {
            "id": "q010",
            "category": "numeric",
            "question": "How many total advertised vacancies are available in SSC CGL 2026?",
            "expected_answer": "Total 14,000 Group B and Group C posts.",
            "relevant_chunks": find_chunk_ids("ssc", "14,000"),
            "relevant_pages": [2],
            "document": "SSC_CGL_Recruitment_Notice_2026.pdf"
        },
        {
            "id": "q011",
            "category": "date",
            "question": "When is the Tier-I Computer Based Exam scheduled for SSC CGL?",
            "expected_answer": "Tier-I Exam is scheduled in September 2026.",
            "relevant_chunks": find_chunk_ids("ssc", "September 2026"),
            "relevant_pages": [1],
            "document": "SSC_CGL_Recruitment_Notice_2026.pdf"
        },

        # Banking IBPS PO Questions
        {
            "id": "q012",
            "category": "numeric",
            "question": "What is the maximum age limit for IBPS PO Probationary Officers?",
            "expected_answer": "The maximum age limit is 30 years.",
            "relevant_chunks": find_chunk_ids("ibps", "Maximum Age: 30 years"),
            "relevant_pages": [2],
            "document": "Banking_IBPS_PO_Notification_2026.pdf"
        },
        {
            "id": "q013",
            "category": "numeric",
            "question": "What is the minimum age limit to apply for IBPS PO?",
            "expected_answer": "The minimum age limit is 20 years.",
            "relevant_chunks": find_chunk_ids("ibps", "Minimum Age: 20 years"),
            "relevant_pages": [2],
            "document": "Banking_IBPS_PO_Notification_2026.pdf"
        },
        {
            "id": "q014",
            "category": "fee",
            "question": "What is the application fee for General candidates in IBPS PO?",
            "expected_answer": "The fee is Rs. 850 inclusive of GST.",
            "relevant_chunks": find_chunk_ids("ibps", "Rs. 850"),
            "relevant_pages": [3],
            "document": "Banking_IBPS_PO_Notification_2026.pdf"
        },
        {
            "id": "q015",
            "category": "fee",
            "question": "What is the intimation fee for SC/ST/PWBD candidates in IBPS PO?",
            "expected_answer": "The fee is Rs. 175 inclusive of GST.",
            "relevant_chunks": find_chunk_ids("ibps", "Rs. 175"),
            "relevant_pages": [3],
            "document": "Banking_IBPS_PO_Notification_2026.pdf"
        },
        {
            "id": "q016",
            "category": "exact_match",
            "question": "What is the basic pay scale for IBPS PO Probationary Officer?",
            "expected_answer": "Basic pay of Rs. 36,000 per month.",
            "relevant_chunks": find_chunk_ids("ibps", "36,000"),
            "relevant_pages": [4],
            "document": "Banking_IBPS_PO_Notification_2026.pdf"
        },

        # UPSC Civil Services Questions
        {
            "id": "q017",
            "category": "numeric",
            "question": "What is the maximum number of attempts allowed for General category in UPSC Civil Services?",
            "expected_answer": "General category candidates are allowed 6 attempts.",
            "relevant_chunks": find_chunk_ids("upsc", "6 attempts"),
            "relevant_pages": [2],
            "document": "UPSC_Civil_Services_Notice_2026.pdf"
        },
        {
            "id": "q018",
            "category": "numeric",
            "question": "How many attempts are allowed for OBC candidates in UPSC Civil Services?",
            "expected_answer": "OBC candidates are allowed 9 attempts.",
            "relevant_chunks": find_chunk_ids("upsc", "9 attempts"),
            "relevant_pages": [2],
            "document": "UPSC_Civil_Services_Notice_2026.pdf"
        },
        {
            "id": "q019",
            "category": "date",
            "question": "When is the Preliminary Examination scheduled for UPSC Civil Services 2026?",
            "expected_answer": "Preliminary Exam Date is 24.05.2026.",
            "relevant_chunks": find_chunk_ids("upsc", "24.05.2026"),
            "relevant_pages": [1],
            "document": "UPSC_Civil_Services_Notice_2026.pdf"
        },
        {
            "id": "q020",
            "category": "fee",
            "question": "What is the application fee for UPSC Civil Services Preliminary Exam?",
            "expected_answer": "Application fee is Rs. 100 for candidates.",
            "relevant_chunks": find_chunk_ids("upsc", "Rs. 100"),
            "relevant_pages": [3],
            "document": "UPSC_Civil_Services_Notice_2026.pdf"
        },

        # ISRO Scientist Questions
        {
            "id": "q021",
            "category": "numeric",
            "question": "What is the maximum age limit for General candidates in ISRO Scientist recruitment?",
            "expected_answer": "Maximum age limit is 28 years.",
            "relevant_chunks": find_chunk_ids("isro", "28 years"),
            "relevant_pages": [2],
            "document": "ISRO_Scientist_Recruitment_2026.pdf"
        },
        {
            "id": "q022",
            "category": "eligibility",
            "question": "What is the minimum aggregate percentage required for ISRO Scientist/Engineer?",
            "expected_answer": "Minimum first class with aggregate 65% marks or CGPA 6.84/10.",
            "relevant_chunks": find_chunk_ids("isro", "65%"),
            "relevant_pages": [3],
            "document": "ISRO_Scientist_Recruitment_2026.pdf"
        },
        {
            "id": "q023",
            "category": "exact_match",
            "question": "What is the pay level and starting basic pay for ISRO Scientist 'SC'?",
            "expected_answer": "Level-10 of Pay Matrix with starting basic pay of Rs. 56,100 per month.",
            "relevant_chunks": find_chunk_ids("isro", "56,100"),
            "relevant_pages": [2],
            "document": "ISRO_Scientist_Recruitment_2026.pdf"
        },
        {
            "id": "q024",
            "category": "fee",
            "question": "What is the application fee for ISRO Scientist recruitment?",
            "expected_answer": "Application fee is Rs. 250 for all candidates.",
            "relevant_chunks": find_chunk_ids("isro", "Rs. 250"),
            "relevant_pages": [3],
            "document": "ISRO_Scientist_Recruitment_2026.pdf"
        },

        # Cross-Document / Comparison Questions
        {
            "id": "q025",
            "category": "cross_document",
            "question": "Which exam has a maximum age limit of 28 years for General category?",
            "expected_answer": "ISRO Scientist/Engineer recruitment has a maximum age limit of 28 years.",
            "relevant_chunks": find_chunk_ids("isro", "28 years"),
            "relevant_pages": [2],
            "document": "ISRO_Scientist_Recruitment_2026.pdf"
        },
        {
            "id": "q026",
            "category": "cross_document",
            "question": "Compare the application fee for General candidates between IBPS PO and SSC CGL.",
            "expected_answer": "IBPS PO application fee is Rs. 850, whereas SSC CGL application fee is Rs. 100.",
            "relevant_chunks": find_chunk_ids("ibps", "Rs. 850") + find_chunk_ids("ssc", "Rs. 100"),
            "relevant_pages": [3],
            "document": "Banking_IBPS_PO_Notification_2026.pdf"
        },
        {
            "id": "q027",
            "category": "cross_document",
            "question": "Which exam recruitment has a starting basic pay of Rs. 56,100 per month?",
            "expected_answer": "ISRO Scientist/Engineer Level-10 post has a starting basic pay of Rs. 56,100.",
            "relevant_chunks": find_chunk_ids("isro", "56,100"),
            "relevant_pages": [2],
            "document": "ISRO_Scientist_Recruitment_2026.pdf"
        },

        # Ungrounded Questions (Unsupported / Off-topic)
        {
            "id": "q028",
            "category": "ungrounded",
            "question": "What is the physical endurance test requirement for Indian Air Force Commercial Pilot?",
            "expected_answer": "I could not find sufficient information in the uploaded documents.",
            "relevant_chunks": [],
            "relevant_pages": [],
            "document": "None"
        },
        {
            "id": "q029",
            "category": "ungrounded",
            "question": "What is the salary structure for NASA Space Shuttle Commander?",
            "expected_answer": "I could not find sufficient information in the uploaded documents.",
            "relevant_chunks": [],
            "relevant_pages": [],
            "document": "None"
        },
        {
            "id": "q030",
            "category": "ungrounded",
            "question": "What is the height requirement for Merchant Navy Officer?",
            "expected_answer": "I could not find sufficient information in the uploaded documents.",
            "relevant_chunks": [],
            "relevant_pages": [],
            "document": "None"
        }
    ]

    base_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
    output_path = os.path.join(base_dir, "evaluation", "datasets", "multi_doc_eval.json")
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(dataset, f, indent=2)

    print(f"Saved 30-question evaluation dataset to: {output_path}")
    return output_path


if __name__ == "__main__":
    build_and_save_multi_doc_dataset()
