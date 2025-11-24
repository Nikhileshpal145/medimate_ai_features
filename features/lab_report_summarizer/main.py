
import fitz  # PyMuPDF
import os
import nltk
from nltk.tokenize import sent_tokenize, word_tokenize
from nltk.corpus import stopwords
from collections import defaultdict

def download_nltk_data():
    """Downloads the necessary NLTK data."""
    try:
        nltk.data.find('tokenizers/punkt')
    except LookupError:
        print("NLTK 'punkt' tokenizer not found. Downloading...")
        nltk.download('punkt')
    try:
        nltk.data.find('corpora/stopwords')
    except LookupError:
        print("NLTK 'stopwords' not found. Downloading...")
        nltk.download('stopwords')

def extract_text_from_pdf(pdf_path):
    """Extracts text from a PDF file."""
    try:
        doc = fitz.open(pdf_path)
        text = ""
        for page in doc:
            text += page.get_text()
        return text
    except Exception as e:
        return f"Error reading PDF: {e}"

def summarize_text(text, num_sentences=2):
    """Generates an extractive summary of the given text."""
    # Ensure NLTK data is available
    download_nltk_data()

    sentences = sent_tokenize(text)
    if not sentences:
        return "No text to summarize."

    stop_words = set(stopwords.words('english'))
    words = word_tokenize(text.lower())
    words = [word for word in words if word.isalpha() and word not in stop_words]

    word_freq = defaultdict(int)
    for word in words:
        word_freq[word] += 1

    sentence_scores = defaultdict(int)
    for i, sentence in enumerate(sentences):
        sentence_words = word_tokenize(sentence.lower())
        for word in sentence_words:
            if word in word_freq:
                sentence_scores[i] += word_freq[word]

    sorted_sentences = sorted(sentence_scores.items(), key=lambda x: x[1], reverse=True)
    
    top_sentence_indices = sorted([item[0] for item in sorted_sentences[:num_sentences]])
    
    summary = " ".join([sentences[i] for i in top_sentence_indices])
    return summary

def main():
    print("Running Lab Report Summarizer")
    
    data_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
    
    doctor_report_path = os.path.join(data_dir, 'doctor_report.pdf')
    patient_report_path = os.path.join(data_dir, 'patient_report.pdf')

    print("\n--- Doctor Report Summary ---")
    doctor_text = extract_text_from_pdf(doctor_report_path)
    doctor_summary = summarize_text(doctor_text)
    print(doctor_summary)

    print("\n--- Patient Report Summary ---")
    patient_text = extract_text_from_pdf(patient_report_path)
    patient_summary = summarize_text(patient_text)
    print(patient_summary)

if __name__ == "__main__":
    main()
