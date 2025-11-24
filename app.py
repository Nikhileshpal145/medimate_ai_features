import argparse

from features.lab_report_summarizer.main import main as lab_report_summarizer_main
from features.fake_medicine_detection.main import main as fake_medicine_detection_main
from features.mental_health_emotion_ai.main import main as mental_health_emotion_ai_main
from features.prescription_ocr_interaction_checker.main import main as prescription_ocr_interaction_checker_main
from features.patient_history_pdf.main import main as patient_history_pdf_main

def main():
    parser = argparse.ArgumentParser(description="Medimate AI Features")
    parser.add_argument("feature", choices=["lab_report", "fake_medicine", "mental_health", "prescription_ocr", "patient_history_pdf"], help="The feature to run")
    args = parser.parse_args()

    if args.feature == "lab_report":
        lab_report_summarizer_main()
    elif args.feature == "fake_medicine":
        fake_medicine_detection_main()
    elif args.feature == "mental_health":
        mental_health_emotion_ai_main()
    elif args.feature == "prescription_ocr":
        prescription_ocr_interaction_checker_main()
    elif args.feature == "patient_history_pdf":
        patient_history_pdf_main()

if __name__ == "__main__":
    main()