# agent.py (Final Corrected Version)
import requests
import json

API_URL = "http://fusion-api:8000/predict"

def monitor_and_report():
    print("🤖 IDS Agent Started. Monitoring for activity...")
    
    # Create a dummy data point with more than enough features.
    # The API will pick the ones it needs based on the training_columns files.
    dummy_features = {f'feature_{i}': float(i) for i in range(100)}
    
    # A specific BETH feature that is likely to be in the training columns
    dummy_features['processId'] = 1050.0
    dummy_features['returnValue'] = -1.0
    
    # A specific CICIDS2017 feature
    dummy_features['Flow Duration'] = 85000.0
    
    payload = {"features": dummy_features}

    try:
        print(f"\nSending data to Fusion API at {API_URL}...")
        response = requests.post(API_URL, json=payload)
        response.raise_for_status()

        result = response.json()
        print("\n--- 📜 Fusion API Response ---")
        print(json.dumps(result, indent=2))
        
        if result.get("is_threat"):
            print("\n🚨🚨🚨 ACTION: Threat Detected! Triggering honeypot... 🚨🚨🚨")
        else:
            print("\n✅ ACTION: Systems normal.")

    except requests.exceptions.HTTPError as e:
        print(f"\n❌ An error occurred: {e.response.status_code} {e.response.reason}")
        print(f"Server response: {e.response.text}")
    except Exception as e:
        print(f"\nAn unexpected error occurred: {e}")

if __name__ == "__main__":
    monitor_and_report()