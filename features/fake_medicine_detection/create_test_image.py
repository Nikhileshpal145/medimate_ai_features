
from PIL import Image, ImageDraw, ImageFont

def create_medicine_box_image():
    """
    Generates a simple, synthetic medicine box image for OCR testing.
    """
    width, height = 600, 400
    img = Image.new('RGB', (width, height), color='white')
    draw = ImageDraw.Draw(img)

    try:
        font_brand = ImageFont.truetype("DejaVuSans-Bold.ttf", size=50)
        font_header = ImageFont.truetype("DejaVuSans.ttf", size=30)
        font_body = ImageFont.truetype("DejaVuSans.ttf", size=20)
    except IOError:
        print("Default fonts not found, using basic font.")
        font_brand = ImageFont.load_default()
        font_header = ImageFont.load_default()
        font_body = ImageFont.load_default()

    # --- Medicine Box Content ---
    draw.rectangle((10, 10, width - 10, height - 10), outline='blue', width=3)
    
    draw.text((40, 40), "Medisynco", fill='blue', font=font_brand)
    
    draw.text((40, 120), "Amoxicillin 500mg", fill='black', font=font_header)
    draw.text((40, 160), "20 Capsules", fill='black', font=font_body)

    draw.text((40, 250), "Batch No: AX12345", fill='black', font=font_body)
    draw.text((40, 280), "Expiry Date: 2027-10", fill='black', font=font_body)
    
    draw.text((350, 350), "PharmaCorp Inc.", fill='gray', font=font_body)


    img.save('features/fake_medicine_detection/data/sample_medicine_box.png')
    print("Successfully created 'sample_medicine_box.png'")

if __name__ == "__main__":
    create_medicine_box_image()
