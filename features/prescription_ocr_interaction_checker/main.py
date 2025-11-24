import pytesseract
from PIL import Image
import requests
import re
import os

def get_rxcui(drug_name):
    """Get the RxCUI for a given drug name."""
    url = f"https://rxnav.nlm.nih.gov/REST/rxcui.json?name={drug_name}"
    try:
        response = requests.get(url)
        response.raise_for_status()
        data = response.json()
        return data.get("idGroup", {}).get("rxnormId", [None])[0]
    except requests.exceptions.RequestException as e:
        print(f"Error fetching RxCUI for {drug_name}: {e}")
        return None

def get_interactions(rxcuis):
    """Get drug interactions for a list of RxCUIs."""
    rxcui_str = "+".join(rxcuis)
    url = f"https://rxnav.nlm.nih.gov/REST/interaction/list.json?rxcuis={rxcui_str}"
    try:
        response = requests.get(url)
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        print(f"Error fetching interactions: {e}")
        return None

def extract_drugs_from_text(text):
    """Extract drug names from the OCR text."""
    drugs = []
    # Find the part of the text after 'Rx:'
    rx_part = re.search(r"Rx:(.*)", text, re.DOTALL)
    if rx_part:
        # Split into lines and clean up
        lines = rx_part.group(1).strip().split('\n')
        for line in lines:
            # Extract the drug name (assuming the first word is the drug)
            match = re.match(r"\s*(\w+)", line)
            if match:
                drugs.append(match.group(1))
    return drugs

def main():
    """
    Main function to perform OCR on a prescription, extract drug names,
    and check for interactions.
    """
    # Construct the path to the image file
    # This assumes the script is run from the root of the project
    image_path = os.path.join(os.path.dirname(__file__), 'data', 'sample_prescription.png')

    try:
        # Perform OCR on the image
        text = pytesseract.image_to_string(Image.open(image_path))
        print("--- Extracted Text from Prescription ---")
        print(text)
        print("----------------------------------------")

        # Extract drug names from the text
        drug_names = extract_drugs_from_text(text)
        if not drug_names:
            print("Could not extract any drug names from the prescription.")
            return

        print(f"Found drugs: {', '.join(drug_names)}")

        # Get RxCUIs for each drug
        rxcuis = [rxcui for drug in drug_names if (rxcui := get_rxcui(drug)) is not None]

        if not rxcuis:
            print("Could not find RxCUIs for the extracted drugs.")
            return

        # Check for interactions
        interactions = get_interactions(rxcuis)

        if interactions and "fullInteractionTypeGroup" in interactions:
            print("\n--- Drug Interaction Report ---")
            for group in interactions["fullInteractionTypeGroup"]:
                for interaction_type in group["fullInteractionType"]:
                    for interaction_pair in interaction_type["interactionPair"]:
                        print(f"Interaction between {interaction_pair['interactionConcept'][0]['minConceptItem']['name']} and {interaction_pair['interactionConcept'][1]['minConceptItem']['name']}:")
                        print(f"  - Severity: {interaction_pair['severity']}")
                        print(f"  - Description: {interaction_pair['description']}")
                        print("-" * 20)
        else:
            print("\nNo significant drug interactions found.")

    except FileNotFoundError:
        print(f"Error: The image file was not found at {image_path}")
    except Exception as e:
        print(f"An error occurred: {e}")


if __name__ == "__main__":
    main()