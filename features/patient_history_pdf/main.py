
import os
from fpdf import FPDF
from features.lab_report_summarizer.main import extract_text_from_pdf
import pytesseract
from PIL import Image

class PDF(FPDF):
    def header(self):
        self.set_font('Arial', 'B', 12)
        self.cell(0, 10, 'Patient Medical Report', 0, 1, 'C')

    def chapter_title(self, title):
        self.set_font('Arial', 'B', 12)
        self.cell(0, 10, title, 0, 1, 'L')
        self.ln(5)

    def chapter_body(self, body):
        self.set_font('Arial', '', 12)
        self.multi_cell(0, 10, body)
        self.ln()

def generate_patient_report_pdf():
    """
    Generates a PDF report containing patient history from PDF reports
    and prescription details from an image.
    """
    data_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
    
    # Paths to source files
    doctor_report_path = os.path.join(data_dir, 'doctor_report.pdf')
    patient_report_path = os.path.join(data_dir, 'patient_report.pdf')
    prescription_image_path = os.path.join(data_dir, 'sample_prescription.png')

    # Create instance of FPDF
    pdf = PDF()
    pdf.add_page()

    # --- Doctor Report ---
    pdf.chapter_title('Doctor Report Summary')
    doctor_text = extract_text_from_pdf(doctor_report_path)
    pdf.chapter_body(doctor_text)

    # --- Patient Report ---
    pdf.chapter_title('Patient Report Summary')
    patient_text = extract_text_from_pdf(patient_report_path)
    pdf.chapter_body(patient_text)

    # --- Prescription from Image ---
    pdf.chapter_title('Prescription Details')
    try:
        prescription_text = pytesseract.image_to_string(Image.open(prescription_image_path))
        pdf.chapter_body(prescription_text)
    except Exception as e:
        pdf.chapter_body(f"Error processing prescription image: {e}")

    # Define the results directory
    results_dir = os.path.join(os.path.dirname(__file__), 'results')
    if not os.path.exists(results_dir):
        os.makedirs(results_dir)

    # Save the PDF
    output_path = os.path.join(results_dir, 'patient_history_and_prescription.pdf')
    pdf.output(output_path)
    print(f"Successfully generated PDF: {output_path}")

def main():
    print("Generating Patient History and Prescription PDF Report...")
    generate_patient_report_pdf()

if __name__ == "__main__":
    main()
