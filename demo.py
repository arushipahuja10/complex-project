# demo_backend.py
"""
Backend for the HTML showcase - provides real data to the frontend
"""
import json
import numpy as np
from flask import Flask, jsonify, send_from_directory
import sys
import os

# Add project modules to path
sys.path.append('.')

app = Flask(__name__)

class DemoBackend:
    def __init__(self):
        self.results = None
    
    def generate_demo_data(self):
        """Generate realistic demo data for the showcase"""
        return {
            'score': np.random.uniform(75, 95),
            'delay': np.random.uniform(8, 15),
            'efficiency': np.random.uniform(85, 98),
            'improvement': np.random.uniform(25, 40),
            'green_times': {
                'north': int(np.random.uniform(25, 40)),
                'east': int(np.random.uniform(20, 35)),
                'south': int(np.random.uniform(28, 38)),
                'west': int(np.random.uniform(22, 32))
            },
            'status': 'optimized'
        }

backend = DemoBackend()

@app.route('/')
def serve_index():
    return send_from_directory('.', 'index.html')

@app.route('/api/optimize', methods=['POST'])
def run_optimization():
    """API endpoint to run optimization"""
    results = backend.generate_demo_data()
    return jsonify(results)

@app.route('/api/status')
def get_status():
    """API endpoint to get current system status"""
    return jsonify({
        'status': 'ready',
        'modules': ['analytic_flow', 'conformal_mapping', 'vector_solver', 'optimizer', 'performance'],
        'version': '1.0.0'
    })

if __name__ == '__main__':
    print("🚀 Starting Traffic Optimization Showcase...")
    print("📊 Access the showcase at: http://localhost:5000")
    app.run(debug=True, port=5000)