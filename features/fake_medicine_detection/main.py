
from PIL import Image
import pytesseract
import os

# A simple database of known genuine medications
KNOWN_MEDICATIONS = [
    "amoxicillin",
    "lipitor",
    "atorvastatin",
    "lisinopril",
    "metformin"
]

def extract_text_from_image(image_path):
    """
    Performs OCR on an image file and returns the extracted text.
    """
    try:
        text = pytesseract.image_to_string(Image.open(image_path))
        return text.lower()
    except FileNotFoundError:
        print(f"Error: Image file not found at '{image_path}'")
        return ""
    except pytesseract.TesseractNotFoundError:
        print("Error: Tesseract is not installed or not in your PATH.")
        return ""

def check_authenticity(text):
    """
    Checks for the presence of known medication names in the text.
    Returns the name of the found medication or None.
    """
    for med in KNOWN_MEDICATIONS:
        if med in text:
            return med
    return None

def main():
    print("Running Fake Medicine Detection (OCR-based)")
    
    image_path = os.path.join(os.path.dirname(__file__), 'data', 'sample_medicine_box.png')

    if not os.path.exists(image_path):
        print(f"\nTest image not found at '{image_path}'")
        print("Please run 'python3 features/fake_medicine_detection/create_test_image.py' to generate it.")
        return

    print(f"\nAnalyzing image: {image_path}")
    
    # 1. Extract text from the image
    extracted_text = extract_text_from_image(image_path)
    if not extracted_text.strip():
        print("Could not extract any text from the image. It might be blank or corrupted.")
        return
        
    print("\n--- Extracted Text (lowercase) ---")
    print(extracted_text)
    print("------------------------------------")

    # 2. Check for known medication names
    found_medication = check_authenticity(extracted_text)

    # 3. Report the result
    print("\n--- Authenticity Check ---")
    if found_medication:
        print(f"Result: LIKELY GENUINE")
        print(f"Reason: Found known medication '{found_medication.title()}' in the text.")
    else:
        print(f"Result: POTENTIALLY FAKE OR UNKNOWN")
        print(f"Reason: No known medication name was found in the extracted text.")
    print("--------------------------\n")
    print("Disclaimer: This is a simple OCR-based check and not a guarantee of authenticity.")


if __name__ == "__main__":
    main()
