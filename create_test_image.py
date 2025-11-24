
from PIL import Image, ImageDraw, ImageFont

def create_prescription_image():
    """
    Generates a simple, synthetic prescription image for OCR testing.
    """
    width, height = 600, 400
    img = Image.new('RGB', (width, height), color='white')
    draw = ImageDraw.Draw(img)

    # Try to use a common font, fallback to default if not found
    try:
        font_header = ImageFont.truetype("DejaVuSans.ttf", size=30)
        font_body = ImageFont.truetype("DejaVuSans.ttf", size=20)
    except IOError:
        print("Default font not found, using basic font.")
        font_header = ImageFont.load_default()
        font_body = ImageFont.load_default()

    # --- Prescription Content ---
    draw.text((20, 20), "Dr. Emily Carter, MD", fill='black', font=font_header)
    draw.text((20, 60), "123 Health St, Wellness City", fill='black', font=font_body)
    draw.line((20, 90, 580, 90), fill='black', width=2)

    draw.text((20, 110), "Patient: John Doe", fill='black', font=font_body)
    draw.text((20, 140), "Date: 2025-11-23", fill='black', font=font_body)

    draw.text((20, 190), "Rx:", fill='black', font=font_header)
    
    # Medication list
    draw.text((40, 240), "Lisinopril 10mg", fill='black', font=font_body)
    draw.text((40, 270), "Metformin 500mg", fill='black', font=font_body)
    draw.text((40, 300), "Atorvastatin 20mg", fill='black', font=font_body)
    
    draw.line((20, 350, 580, 350), fill='black', width=2)
    draw.text((450, 360), "Signature: E. Carter", fill='black', font=font_body)

    img.save('sample_prescription.png')
    print("Successfully created 'sample_prescription.png'")

if __name__ == "__main__":
    create_prescription_image()
