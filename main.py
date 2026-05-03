import sys
from pathlib import Path
from flask import Flask, request, jsonify
from src.core.cache.shared_memory import shared_memory
from src.core.func.server_func import server_start
from src.core.func.return_core_result import CoreResult
from src.core.session.session_orchestrator import process_session as process_request

app = Flask(__name__)

@app.route("/")
def read_root():
    return {"message": "Hello, World!"}

@app.route("/c_request/start", methods=["POST"])
def c_request_initialise():
    try:    
        data = request.get_json()
        result = process_request(request.path.lstrip("/"), data)
        return jsonify(result.to_dict()), 200
    except Exception as e:
        return jsonify(CoreResult(error=str(e)).to_dict()), 400

if __name__ == "__main__":
    server_start(app)
