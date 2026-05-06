from flask import Blueprint, jsonify
from vehicle_maintenance_scheduler.services.scheduler_service import schedule_maintenance
from logging_middleware.utils.logger import Log

scheduler_bp = Blueprint('scheduler', __name__)

@scheduler_bp.route('/schedule/<depot_id>', methods=['GET'])
def get_schedule(depot_id):
    Log("backend", "info", "handler", f"Scheduling request for depot {depot_id}")

    try:
        result, status_code = schedule_maintenance(depot_id)
        return jsonify(result), status_code

    except Exception as e:
        Log("backend", "error", "handler", f"Error: {str(e)}")
        return jsonify({"error": "Internal server error"}), 500