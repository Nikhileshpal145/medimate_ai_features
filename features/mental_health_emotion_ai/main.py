
import pandas as pd
from sklearn.tree import DecisionTreeClassifier
import os

def train_symptom_model(data_path):
    """
    Loads the symptom data and trains a simple Decision Tree model.
    """
    try:
        df = pd.read_csv(data_path)
    except FileNotFoundError:
        print(f"Error: Symptom data not found at '{data_path}'")
        return None, None

    # Clean column names (remove leading/trailing spaces)
    df.columns = df.columns.str.strip()
    
    # Ensure all symptom columns are numeric, fill NaNs
    symptom_cols = [col for col in df.columns if col != 'priority']
    for col in symptom_cols:
        df[col] = pd.to_numeric(df[col], errors='coerce')
    df.dropna(inplace=True)

    if 'priority' not in df.columns or df.empty:
        print("Error: 'priority' column not found or data is empty after cleaning.")
        return None, None

    X = df[symptom_cols]
    y = df['priority']
    
    model = DecisionTreeClassifier(random_state=42)
    model.fit(X, y)
    
    return model, symptom_cols

def main():
    print("Running Mental Health AI (Symptom-based Priority Assessment)")
    
    data_path = os.path.join(os.path.dirname(__file__), 'data', 'symptoms.csv')
    
    # 1. Train the model
    model, symptom_columns = train_symptom_model(data_path)

    if model is None:
        print("Halting execution due to model training failure.")
        return

    # 2. Define a sample case
    # This represents a user selecting 'fever', 'cough', and 'headache'
    sample_symptoms = {symptom: 0 for symptom in symptom_columns}
    sample_symptoms['fever'] = 1
    sample_symptoms['cough'] = 1
    sample_symptoms['headache'] = 1
    
    print("\n--- Sample Case ---")
    print("Symptoms: Fever, Cough, Headache")
    print("---------------------")

    # 3. Make a prediction
    try:
        input_df = pd.DataFrame([sample_symptoms])
        input_df = input_df[symptom_columns] # Ensure column order
        
        prediction = model.predict(input_df)[0]
        probabilities = model.predict_proba(input_df)[0]
        confidence = probabilities.max()
        
        print("\n--- Assessment Result ---")
        print(f"Predicted Priority Level: {prediction.upper()}")
        print(f"Confidence: {confidence:.2%}")
        print("-------------------------\n")
        print("Disclaimer: This is a simplified prediction based on a small dataset. It is not a substitute for professional medical advice.")

    except Exception as e:
        print(f"An error occurred during prediction: {e}")


if __name__ == "__main__":
    main()
