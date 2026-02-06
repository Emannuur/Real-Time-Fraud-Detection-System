from flask import Flask, request, jsonify, render_template
import pandas as pd
import logging
import numpy as np
import uuid
from datetime import datetime
from multiprocessing import Pool, cpu_count
app = Flask(__name__)
# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)
# Load dataset
DATASET_FILE = "dataset/Fraud_data.csv"
try:
 dataset = pd.read_csv(DATASET_FILE, parse_dates=["timestamp"])
 logger.info(f"Loaded dataset with {len(dataset)} records.")
except Exception as e:
 logger.error(f"Failed to load dataset: {e}")
 dataset = None
def detect_single_transaction(transaction):
 """
 Detect fraud for a single transaction.
 :param transaction: A dictionary containing transaction details.
 :return: A dictionary with fraud detection status.
 """
 try:
 # Extract transaction details
 transaction_id = transaction.get("transaction_id", str(uuid.uuid4()))
 amount = float(transaction["amount"])
 user_id = transaction["user_id"]
 timestamp = transaction["timestamp"]
 country = transaction["country"]
 device_type = transaction["device_type"]
 payment_method = transaction["payment_method"]
 browser = transaction["browser"]
 ip_address = transaction["ip_address"]
 # Fraud detection logic
 fraud_status = "Safe"
 if amount > 5000: # High transaction amount
 fraud_status = "Fraudulent"
 if country in ["Antarctica", "North Korea", "Unusual_Country"]: # Suspicious country
 fraud_status = "Fraudulent"
 if device_type == "Unknown" or browser == "Unknown": # Suspicious device/browser
 fraud_status = "Fraudulent"
 if ip_address.startswith("192.168.1"): # Suspicious IP
 fraud_status = "Fraudulent"
 return {
 "transaction_id": transaction_id,
 "user_id": user_id,
 "amount": amount,
 "timestamp": timestamp,
 "country": country,
 "device_type": device_type,
 "payment_method": payment_method,
 "browser": browser,
 "ip_address": ip_address,
 "fraud_status": fraud_status
 }
 except Exception as e:
 logger.error(f"Error in transaction processing: {e}")
 return {"error": str(e)}
@app.route('/')
def index():
 """Render the home page."""
 return render_template('index.html')
 @app.route('/detect', methods=['POST'])
def detect_fraud():
 """
 Detect fraud for a batch of transactions using parallel processing.
 """
 try:
 data = request.json
 logger.info(f"Received JSON Data: {data}")
 if not isinstance(data, list):
 return jsonify({"message": "Request must be a list of transactions"}), 400
 # Validate required fields for each transaction
 for transaction in data:
 if not all(key in transaction for key in ["amount", "user_id", "timestamp", "country",
"device_type", "payment_method", "browser", "ip_address"]):
 return jsonify({"message": "Missing required fields in one or more transactions"}), 400
 # Use multiprocessing for parallel fraud detection
 with Pool(cpu_count()) as pool:
 results = pool.map(detect_single_transaction, data)
 return jsonify({
 "message": "Fraud detection completed",
 "results": results
 }), 200
 except Exception as e:
 logger.error(f"Error occurred: {e}")
 return jsonify({"message": "An error occurred while processing the request."}), 500
@app.route('/analyze_dataset', methods=['GET'])
def analyze_dataset():
 """
 Analyze the dataset and return fraud statistics.
 """
 try:
 if dataset is None:
 return jsonify({"message": "Dataset not loaded"}), 500
 # Compute statistics
 total_transactions = len(dataset)
 fraud_transactions = dataset[dataset["is_fraud"] == 1]
 safe_transactions = dataset[dataset["is_fraud"] == 0]
 fraud_percentage = round((len(fraud_transactions) / total_transactions) * 100, 2)
 return jsonify({
	 "total_transactions": total_transactions,
 "fraud_transactions": len(fraud_transactions),
 "safe_transactions": len(safe_transactions),
 "fraud_percentage": fraud_percentage,
 }), 200
 except Exception as e:
 logger.error(f"Error analyzing dataset: {e}")
 return jsonify({"message": "Failed to analyze dataset."}), 500
if __name__ == "__main__":
 app.run(host="0.0.0.0", port=5000, debug=True)