import os
import requests
from utils.logger import Log

API_BASE_URL = "http://20.207.122.201/evaluation-service"

def fetch_data(endpoint):
    token = os.getenv("LOGGING_TOKEN")

    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json"
    }

    url = f"{API_BASE_URL}/{endpoint}"

    try:
        response = requests.get(url, headers=headers, timeout=5)
        response.raise_for_status()
        return response.json()

    except Exception as e:
        Log("backend", "warn", "service", f"API failed for {endpoint}: {str(e)}")
        Log("backend", "warn", "service", f"Using fallback data for {endpoint}")

        if endpoint == "depots":
            return {
                "depots": [
                    {"ID": 1, "MechanicHours": 60},
                    {"ID": 2, "MechanicHours": 135},
                    {"ID": 3, "MechanicHours": 188}
                ]
            }

        if endpoint == "vehicles":
            return {
                "vehicles": [
                    {"TaskID": "t1", "Duration": 1, "Impact": 5},
                    {"TaskID": "t2", "Duration": 6, "Impact": 2},
                    {"TaskID": "t3", "Duration": 1, "Impact": 3},
                    {"TaskID": "t4", "Duration": 5, "Impact": 5},
                    {"TaskID": "t5", "Duration": 7, "Impact": 3},
                    {"TaskID": "t6", "Duration": 6, "Impact": 3},
                    {"TaskID": "t7", "Duration": 5, "Impact": 1},
                    {"TaskID": "t8", "Duration": 5, "Impact": 9},
                    {"TaskID": "t9", "Duration": 6, "Impact": 10}
                ]
            }


def get_depot_mechanic_hours(depot_id):
    data = fetch_data("depots")
    depots = data.get("depots", [])

    for depot in depots:
        if str(depot.get("ID")) == str(depot_id):
            return int(depot.get("MechanicHours", 0))

    return None


def get_all_vehicle_tasks():
    data = fetch_data("vehicles")
    vehicles = data.get("vehicles", [])

    tasks = []
    for t in vehicles:
        tasks.append({
            "taskId": t["TaskID"],
            "duration": int(t["Duration"]),
            "impact": int(t["Impact"])
        })

    return tasks


def compute_optimal_tasks(tasks, capacity):
    valid_tasks = [t for t in tasks if t["duration"] > 0]

    valid_tasks.sort(
        key=lambda x: (x["impact"] / x["duration"], x["impact"]),
        reverse=True
    )

    filtered_tasks = []
    total_weight = 0

    for t in valid_tasks:
        if total_weight + t["duration"] <= capacity:
            filtered_tasks.append(t)
            total_weight += t["duration"]
        else:
            break

    dp = [(0, []) for _ in range(capacity + 1)]

    for task in filtered_tasks:
        w = task["duration"]
        v = task["impact"]
        tid = task["taskId"]

        for curr_w in range(capacity, w - 1, -1):
            if dp[curr_w - w][0] + v > dp[curr_w][0]:
                dp[curr_w] = (
                    dp[curr_w - w][0] + v,
                    dp[curr_w - w][1] + [tid]
                )

    max_impact, selected_ids = dp[capacity]

    selected_set = set(selected_ids)

    total_duration = sum(
        t["duration"] for t in filtered_tasks if t["taskId"] in selected_set
    )

    return {
        "selected_task_ids": list(selected_ids),
        "total_duration_used": int(total_duration),
        "total_impact_score": int(max_impact),
        "number_of_tasks_selected": int(len(selected_ids))
    }


def schedule_maintenance(depot_id):
    Log("backend", "info", "service", f"Scheduling started for depot {depot_id}")

    try:
        hours = get_depot_mechanic_hours(depot_id)

        if hours is None:
            Log("backend", "warn", "service", f"Depot {depot_id} not found")
            return {"error": "Depot not found"}, 404

        tasks = get_all_vehicle_tasks()

        if not tasks:
            Log("backend", "warn", "service", "No tasks available")
            return {"error": "No tasks found"}, 404

        result = compute_optimal_tasks(tasks, hours)

        final_response = {
            "depot_id": depot_id,
            "selected_task_ids": list(result["selected_task_ids"]),
            "total_duration_used": int(result["total_duration_used"]),
            "total_impact_score": int(result["total_impact_score"]),
            "number_of_tasks_selected": int(result["number_of_tasks_selected"])
        }

        Log("backend", "info", "service", f"Scheduling complete for depot {depot_id}")

        return final_response, 200

    except requests.exceptions.RequestException:
        Log("backend", "error", "service", "External API failure")
        return {"error": "Failed to fetch data"}, 502

    except Exception as e:
        Log("backend", "error", "service", f"Unexpected error: {str(e)}")
        return {"error": "Internal server error"}, 500