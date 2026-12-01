import json
import os

ENV_WAYPOINTS = {
    "agricultural_field": [
        {"id": "wp_entry", "name": "Field Main Gate", "x": 2, "y": 2, "description": "Vehicle entry and recharging pad"},
        {"id": "wp_crop_a", "name": "Crop Row Alpha (Corn)", "x": 8, "y": 6, "description": "Monitored corn crop line with dense foliage"},
        {"id": "wp_pump", "name": "Irrigation Pump Station", "x": 16, "y": 14, "description": "High-pressure drip irrigation distribution point"},
        {"id": "wp_silo", "name": "Grain Storage Silo", "x": 26, "y": 16, "description": "Bulk collection container and telemetry relay"},
        {"id": "wp_nursery", "name": "Seedling Nursery", "x": 6, "y": 15, "description": "Protected seedbed monitoring zone"}
    ],
    "hospital": [
        {"id": "wp_reception", "name": "Central Reception / Triage", "x": 2, "y": 2, "description": "Entrance hall and dispatch desk"},
        {"id": "wp_pharmacy", "name": "Central Pharmacy", "x": 6, "y": 14, "description": "Medicine storage and automated dispenser"},
        {"id": "wp_nurse_station", "name": "Ward 2 Nurse Station", "x": 12, "y": 6, "description": "Floor monitoring desk with constant personnel movement"},
        {"id": "wp_icu", "name": "ICU Isolation Bay 4", "x": 22, "y": 10, "description": "High-dependency patient bay requiring silent transit"},
        {"id": "wp_airlock", "name": "Sanitization Airlock", "x": 26, "y": 16, "description": "Sterilization zone and battery docking station"}
    ],
    "indoor_room": [
        {"id": "wp_start", "name": "Charging Dock", "x": 2, "y": 2, "description": "Wall-mounted power terminal"},
        {"id": "wp_desk", "name": "Study Desk Zone", "x": 10, "y": 5, "description": "Table leg obstacle zone"},
        {"id": "wp_door", "name": "Corridor Doorway", "x": 25, "y": 16, "description": "Narrow transit threshold"}
    ],
    "warehouse": [
        {"id": "wp_dock", "name": "Loading Bay A", "x": 2, "y": 2, "description": "Cargo arrival conveyor line"},
        {"id": "wp_aisle_3", "name": "Aisle 3 High Shelves", "x": 12, "y": 8, "description": "Narrow storage rack corridor"},
        {"id": "wp_dispatch", "name": "Sorting Hub Outbound", "x": 26, "y": 15, "description": "Final payload staging terminal"}
    ],
    "outdoor_terrain": [
        {"id": "wp_camp", "name": "Basecamp Outpost", "x": 2, "y": 2, "description": "Rover deployment base"},
        {"id": "wp_ridge", "name": "Gravel Ridge Crest", "x": 14, "y": 9, "description": "Elevated survey point with steep rocks"},
        {"id": "wp_beacon", "name": "Telemetry Repeater Beacon", "x": 27, "y": 16, "description": "Remote solar relay mast"}
    ],
    "obstacle_course": [
        {"id": "wp_start", "name": "Starting Gate", "x": 2, "y": 2, "description": "Course start line"},
        {"id": "wp_slalom", "name": "Slalom Section Apex", "x": 15, "y": 10, "description": "High-density obstacle cluster"},
        {"id": "wp_finish", "name": "Finish Pylon", "x": 26, "y": 16, "description": "Precision stop destination zone"}
    ],
    "smart_home": [
        {"id": "wp_living", "name": "Living Room Station", "x": 2, "y": 2, "description": "Base charging area"},
        {"id": "wp_kitchen", "name": "Kitchen Entrance", "x": 12, "y": 7, "description": "Tiled high-traffic transition"},
        {"id": "wp_patio", "name": "Patio Glass Door", "x": 24, "y": 14, "description": "Boundary monitoring perimeter"}
    ],
    "industrial_environment": [
        {"id": "wp_intake", "name": "Assembly Infeed", "x": 2, "y": 2, "description": "Safe robot staging zone"},
        {"id": "wp_welding", "name": "Robotic Welding Bay", "x": 14, "y": 8, "description": "High-temperature safety perimeter"},
        {"id": "wp_outflow", "name": "Finished Goods Transfer", "x": 26, "y": 16, "description": "Overhead gantry crane loading dock"}
    ]
}

def enrich_envs():
    base_dir = r"C:\Users\REHAN CHOUDHARY\.gemini\antigravity\scratch\robots"
    json_path = os.path.join(base_dir, "data", "environments", "environments.json")
    with open(json_path, "r", encoding="utf-8") as f:
        envs = json.load(f)

    for env in envs:
        eid = env["id"]
        if eid in ENV_WAYPOINTS:
            env["predefined_waypoints"] = ENV_WAYPOINTS[eid]
        else:
            # Generic fallback waypoints
            env["predefined_waypoints"] = [
                {"id": f"{eid}_start", "name": "Default Origin", "x": 2, "y": 2, "description": "Designated environment start coordinate"},
                {"id": f"{eid}_mid", "name": "Center Waypoint", "x": 14, "y": 9, "description": "Mid-point navigation checkpoint"},
                {"id": f"{eid}_end", "name": "Destination Terminal", "x": 26, "y": 16, "description": "Designated mission destination"}
            ]

    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(envs, f, indent=2)

    print("[SUCCESS] Enriched environments with environment-dependent waypoints!")

if __name__ == "__main__":
    enrich_envs()
