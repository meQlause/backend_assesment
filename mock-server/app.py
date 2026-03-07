import json
import os
from flask import Flask, jsonify, request
from flask_cors import CORS

app = Flask(__name__)

# Allow All Origin for Testing
CORS(app)

DATA_FILE = os.path.join(os.path.dirname(__file__), 'data', 'customers.json')

def load_data():
    if not os.path.exists(DATA_FILE):
        return []
    with open(DATA_FILE, 'r') as f:
        return json.load(f)

@app.route('/api/health', methods=['GET'])
def health_check():
    return jsonify({"status": "ok"})

@app.route('/api/customers', methods=['GET'])
def get_customers():
    # Dynamic loading on each request we can change the data in the json file and the changes will be reflected in the response
    customers_data = load_data()
    
    page = request.args.get('page', default=1, type=int)
    limit = request.args.get('limit', default=10, type=int)
    
    start = (page - 1) * limit
    end = start + limit
    
    paginated_data = customers_data[start:end]
    
    return jsonify({
        "data": paginated_data,
        "total": len(customers_data),
        "page": page,
        "limit": limit
    })

@app.route('/api/customers/<string:customer_id>', methods=['GET'])
def get_customer_by_id(customer_id):
    # Dynamic loading on each request
    customers_data = load_data()
    
    customer = next((c for c in customers_data if c.get('customer_id') == customer_id), None)
    
    if customer:
        return jsonify(customer)
    else:
        return jsonify({"error": "404 Not Found"}), 404

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)
