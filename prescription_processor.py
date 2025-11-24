
import os
import requests
from PIL import Image, ImageDraw, ImageFont
import pytesseract
from fpdf import FPDF

def generate_test_image_if_not_exists(filename="sample_prescription.png"):
    """
    Generates a simple, synthetic prescription image for OCR testing
    if it doesn't already exist.
    """
    if os.path.exists(filename):
        print(f"'{filename}' already exists. Skipping generation.")
        return

    width, height = 600, 400
    img = Image.new('RGB', (width, height), color='white')
    draw = ImageDraw.Draw(img)

    try:
        font_header = ImageFont.truetype("DejaVuSans.ttf", size=30)
        font_body = ImageFont.truetype("DejaVuSans.ttf", size=20)
    except IOError:
        print("Default font 'DejaVuSans.ttf' not found, using basic font. Text rendering may be poor.")
        font_header = ImageFont.load_default()
        font_body = ImageFont.load_default()

    draw.text((20, 20), "Dr. Emily Carter, MD", fill='black', font=font_header)
    draw.text((20, 60), "123 Health St, Wellness City", fill='black', font=font_body)
    draw.line((20, 90, 580, 90), fill='black', width=2)
    draw.text((20, 110), "Patient: John Doe", fill='black', font=font_body)
    draw.text((20, 140), "Date: 2025-11-23", fill='black', font=font_body)
    draw.text((20, 190), "Rx:", fill='black', font=font_header)
    
    draw.text((40, 240), "Lisinopril 10mg", fill='black', font=font_body)
    draw.text((40, 270), "Metformin 500mg", fill='black', font=font_body)
    draw.text((40, 300), "Atorvastatin 20mg", fill='black', font=font_body)
    
    draw.line((20, 350, 580, 350), fill='black', width=2)
    draw.text((450, 360), "Signature: E. Carter", fill='black', font=font_body)

    img.save(filename)
    print(f"Successfully created '{filename}'")

def extract_text_from_image(image_path):
    """
    Performs OCR on an image file and returns the extracted text.
    Handles errors if the image is not found or Tesseract is not installed.
    """
    try:
        text = pytesseract.image_to_string(Image.open(image_path))
        return text
    except FileNotFoundError:
        print(f"Error: Image file not found at '{image_path}'")
        return None
    except pytesseract.TesseractNotFoundError:
        print("Error: Tesseract is not installed or not in your PATH.")
        print("Please install Tesseract OCR. On Ubuntu: sudo apt-get install tesseract-ocr")
        return None

def parse_medications_from_text(text):
    """
    A simple parser to find known medication names in the OCR text.
    This is a demo implementation and would need to be more robust for real-world use.
    """
    if not text:
        return []
    
    known_medications = ["Lisinopril", "Metformin", "Atorvastatin"]
    found_medications = []
    lines = text.split('\n')
    for line in lines:
        for med in known_medications:
            if med.lower() in line.lower() and med not in found_medications:
                found_medications.append(med)
    return found_medications

def get_rxcui_for_medication(med_name):
    """Fetches the RxCUI identifier for a given medication name."""
    api_url = f"https://rxnav.nlm.nih.gov/REST/rxcui.json?name={med_name}"
    try:
        response = requests.get(api_url)
        response.raise_for_status()
        data = response.json()
        # The RxCUI is usually in idGroup -> rxnormId
        rxcui = data.get('idGroup', {}).get('rxnormId', [None])[0]
        return rxcui
    except requests.exceptions.RequestException as e:
        print(f"API request failed for {med_name}: {e}")
        return None

def check_drug_interactions(medications):
    """
    Checks for interactions between a list of medications using the NIH RxNav API.
    Returns a list of interaction descriptions.
    """
    if len(medications) < 2:
        return {"error": "Need at least two medications to check for interactions.", "interactions": []}

    print("Fetching RxCUI identifiers for medications...")
    rxcuis = [get_rxcui_for_medication(med) for med in medications]
    rxcuis = [rxcui for rxcui in rxcuis if rxcui] # Filter out any None values

    if len(rxcuis) < len(medications):
        print("Warning: Could not find identifiers for all medications. Interaction check may be incomplete.")

    if len(rxcuis) < 2:
        return {"error": "Could not identify enough medications to check for interactions.", "interactions": []}

    rxcui_str = '+'.join(rxcuis)
    api_url = f"https://rxnav.nlm.nih.gov/REST/interaction/list.json?rxcuis={rxcui_str}"
    
    print(f"Checking interactions for RxCUIs: {rxcui_str}")
    try:
        response = requests.get(api_url)
        response.raise_for_status()
        data = response.json()
        
        interactions = []
        if 'fullInteractionTypeGroup' in data:
            for group in data['fullInteractionTypeGroup']:
                for interaction_type in group['fullInteractionType']:
                    for pair in interaction_type['interactionPair']:
                        interactions.append(pair['description'])
        return {"error": None, "interactions": interactions}
    except requests.exceptions.RequestException as e:
        return {"error": f"API request failed for interaction check: {e}", "interactions": []}

class PDF(FPDF):
    def header(self):
        self.set_font('Arial', 'B', 12)
        self.cell(0, 10, 'Medimate - Prescription Analysis Report', 0, 1, 'C')
        self.ln(10)

    def footer(self):
        self.set_y(-15)
        self.set_font('Arial', 'I', 8)
        self.cell(0, 10, f'Page {self.page_no()}', 0, 0, 'C')
        self.cell(0, 10, 'CONFIDENTIAL - For Informational Purposes Only', 0, 0, 'R')

    def chapter_title(self, title):
        self.set_font('Arial', 'B', 12)
        self.cell(0, 10, title, 0, 1, 'L')
        self.ln(5)

    def chapter_body(self, body):
        self.set_font('Arial', '', 12)
        self.multi_cell(0, 10, body)
        self.ln()

def generate_patient_pdf(medications, interactions):
    """Generates a patient-friendly PDF report."""
    pdf = PDF()
    pdf.add_page()
    pdf.chapter_title('Your Medications')
    pdf.chapter_body('\n'.join(f"- {med}" for med in medications))
    
    pdf.chapter_title('Drug Interaction Summary')
    if not interactions:
        pdf.chapter_body("No significant interactions were found among your medications. However, always consult your doctor or pharmacist.")
    else:
        pdf.set_text_color(220, 50, 50) # Red color for warnings
        pdf.chapter_body("IMPORTANT: The following potential interactions were found. Please discuss these with your doctor immediately.")
        pdf.set_text_color(0, 0, 0)
        body = '\n'.join(f"- {desc}" for desc in interactions)
        pdf.chapter_body(body)
        
    pdf.output('patient_report.pdf')
    print("Successfully generated 'patient_report.pdf'")

def generate_doctor_pdf(medications, interactions):
    """Generates a technical PDF report for healthcare professionals."""
    pdf = PDF()
    pdf.add_page()
    pdf.chapter_title('Medication List')
    pdf.chapter_body('\n'.join(f"- {med}" for med in medications))
    
    pdf.chapter_title('Potential Drug-Drug Interactions')
    if not interactions:
        pdf.chapter_body("No significant interactions were found based on the provided list.")
    else:
        body = '\n\n'.join(f"Interaction: {desc}" for desc in interactions)
        pdf.chapter_body(body)
        
    pdf.output('doctor_report.pdf')
    print("Successfully generated 'doctor_report.pdf'")

def process_prescription(image_path):
    """
    Orchestrates the prescription processing workflow.
    1. Extracts text from the image.
    2. Parses medications from the text.
    3. Checks for drug interactions.
    Returns a tuple of (found_medications, interaction_list).
    """
    print("Step 1: Extracting text from image...")
    extracted_text = extract_text_from_image(image_path)
    if not extracted_text:
        print("Halting process due to OCR failure.")
        return [], []

    print("Step 2: Parsing medications from text...")
    medications = parse_medications_from_text(extracted_text)
    if not medications:
        print("No known medications found.")
        return [], []
    print(f"Found medications: {', '.join(medications)}")

    print("Step 3: Checking for drug interactions...")
    interaction_result = check_drug_interactions(medications)
    interactions = []
    if interaction_result["error"]:
        print(f"Error checking interactions: {interaction_result['error']}")
    elif not interaction_result["interactions"]:
        print("No significant drug interactions found.")
    else:
        print("--- Found Drug Interactions ---")
        interactions = interaction_result["interactions"]
        for i, desc in enumerate(interactions):
            print(f"{i+1}. {desc}")
        print("-----------------------------")
    
    return medications, interactions


def main():
    """Main function to orchestrate the prescription processing for standalone execution."""
    print("Starting prescription processing...")
    image_filename = "sample_prescription.png"
    
    # Step 1: Create the test image if it doesn't exist
    generate_test_image_if_not_exists(image_filename)
    
    # Steps 2, 3, 4 are now in process_prescription
    medications, interactions = process_prescription(image_filename)

    if medications:
        # Step 5: Generate PDF reports
        print("\nStep 5: Generating PDF reports...")
        generate_patient_pdf(medications, interactions)
        generate_doctor_pdf(medications, interactions)
    
    print("\nProcessing complete.")


if __name__ == "__main__":
    main()
