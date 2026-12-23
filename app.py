import os
from flask import Flask, render_template, request, jsonify
from Demo import build_demo_system
from navigation import NavigationManager
from models import NavigationSession, Booking
from lookup import LookupManager
from HelperFunctions import time_to_minutes, minutes_to_time, validate_date, format_route

app = Flask(__name__)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, "data")

# Initialize system once on startup
campus, graph, booking_system, priority_queue, request_queue = build_demo_system(DATA_DIR)
navigation_manager = NavigationManager(graph)
lookup_manager = LookupManager(campus)
session = NavigationSession("web_user")
booking_counter = booking_system.count + 1

@app.route("/")
def home():
    return render_template("index.html")

@app.route("/api/buildings", methods=["GET"])
def get_buildings():
    buildings = []
    for b in campus.buildings.values():
        buildings.append({
            "id": b.building_id,
            "name": b.name,
            "rooms": len(b.rooms.keys())
        })
    buildings.sort(key=lambda x: x["id"])
    return jsonify({"buildings": buildings})

@app.route("/api/navigate", methods=["POST"])
def navigate():
    data = request.get_json()
    source = (data.get("source") or "").strip().upper()
    destination = (data.get("destination") or "").strip().upper()

    if not source or not destination:
        return jsonify({"error": "Please enter both source and destination building IDs."}), 400

    route = navigation_manager.navigate(session, source, destination)
    if route is None:
        return jsonify({"error": f"No route found between {source} and {destination}."}), 404

    return jsonify({
        "path": route.path,
        "total_time": route.total_weight,
        "formatted": format_route(route)
    })

@app.route("/api/undo", methods=["POST"])
def undo():
    route = navigation_manager.undo_last_navigation(session)
    if route is None:
        return jsonify({"error": "No route to undo."}), 400
    return jsonify({
        "message": f"Undid route: {route.source_id} -> {route.destination_id}",
        "current_location": session.current_location
    })

@app.route("/api/bookings/day", methods=["GET"])
def bookings_for_day():
    date_str = request.args.get("date", "2026-04-20").strip()
    if not validate_date(date_str):
        return jsonify({"error": "Invalid date format. Use YYYY-MM-DD."}), 400

    bookings = booking_system.get_bookings_for_day(date_str)
    result = []
    for b in bookings:
        result.append({
            "id": b.booking_id,
            "room": b.room_id,
            "title": b.event_title,
            "time": f"{minutes_to_time(b.start_time)}-{minutes_to_time(b.end_time)}",
            "organizer": b.organizer
        })
    return jsonify({"bookings": result})

@app.route("/api/services/next", methods=["GET"])
def next_service():
    req = priority_queue.peek()
    if req is None:
        return jsonify({"error": "No service requests."}), 404
    return jsonify({
        "id": req.request_id,
        "name": req.requester_name,
        "type": req.service_type,
        "description": req.description,
        "priority": req.priority
    })

@app.route("/api/services/serve", methods=["POST"])
def serve_service():
    req = priority_queue.serve_next()
    if req is None:
        return jsonify({"error": "No service requests."}), 400
    return jsonify({"message": f"Served {req.request_id} ({req.service_type})"})

@app.route("/api/lookup/building/<building_id>", methods=["GET"])
def lookup_building(building_id):
    b = lookup_manager.lookup_building(building_id.upper())
    if b is None:
        return jsonify({"error": "Building not found."}), 404
    return jsonify({
        "id": b.building_id,
        "name": b.name,
        "location": b.location,
        "rooms": len(b.rooms.keys())
    })

if __name__ == "__main__":
    app.run(debug=True)