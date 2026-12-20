from pathlib import Path
import fitz
from docx import Document as DocxDocument

SAMPLE_DIR = Path(__file__).resolve().parent.parent / "sample_docs"
SAMPLE_DIR.mkdir(parents=True, exist_ok=True)


def create_sample_docs() -> None:
    # 1. Sample Employee Policy PDF (multi-page)
    pdf1 = fitz.open()
    p1 = pdf1.new_page()
    p1.insert_text(
        (50, 72),
        "Acme Corp Employee Handbook - Demo Document\n\n"
        "Section 1: Remote Work Policy\n"
        "Full-time employees are eligible for hybrid remote work up to 3 days per week.\n"
        "Core collaboration hours are 10:00 AM to 3:00 PM local time.",
    )
    p2 = pdf1.new_page()
    p2.insert_text(
        (50, 72),
        "Section 2: Annual Leave Policy\n"
        "Employees receive 22 days of paid annual leave per calendar year.\n"
        "Unused leave up to 5 days may be carried over to the next year.",
    )
    pdf1.save(str(SAMPLE_DIR / "sample_employee_policy.pdf"))
    pdf1.close()

    # 2. Sample Vendor Contract PDF
    pdf2 = fitz.open()
    c1 = pdf2.new_page()
    c1.insert_text(
        (50, 72),
        "Master Services Agreement - Demo Document\n\n"
        "1. Payment Terms: Invoices are payable within 30 days (Net 30) of receipt.\n"
        "2. Confidentiality: Both parties agree to protect confidential information for 5 years.",
    )
    pdf2.save(str(SAMPLE_DIR / "sample_vendor_contract.pdf"))
    pdf2.close()

    # 3. Sample Word Document (.docx)
    doc = DocxDocument()
    doc.add_heading("IT Security Guidelines (Demo)", level=1)
    doc.add_paragraph(
        "All corporate laptops must use full-disk encryption and automatic screen lock after 5 minutes."
    )
    doc.add_paragraph(
        "Multi-factor authentication (MFA) is mandatory for all cloud and VPN accounts."
    )
    doc.save(str(SAMPLE_DIR / "sample_it_security.docx"))


if __name__ == "__main__":
    create_sample_docs()
    print(f"Sample documents created in {SAMPLE_DIR}")
