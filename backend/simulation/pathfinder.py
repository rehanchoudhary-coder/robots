import heapq
import math
from typing import List, Tuple, Dict, Any, Set

def get_environment_obstacles(env: Any) -> Set[Tuple[int, int]]:
    """
    Returns the set of grid coordinate obstacles (within a 30x20 grid)
    for a given environment, preserving physical layouts for Agriculture and Hospital.
    """
    if not env:
        return set()
    env_id = getattr(env, "id", "") if not isinstance(env, dict) else env.get("id", "")
    if env_id == "agricultural_field":
        # Crop rows / irrigation trenches
        return {(x, y) for x in range(5, 25, 4) for y in range(4, 18, 3)}
    elif env_id == "hospital":
        # Partition walls, nurse station kiosks, and isolation corridors
        return {(x, y) for x in range(4, 25, 5) for y in range(3, 16, 4)}

    # Generic environments (derived deterministically from obstacle count)
    obs = set()
    count = getattr(env, "obstacle_count", 15) if not isinstance(env, dict) else env.get("obstacle_count", 15)
    if count and count > 0:
        step_x = max(2, int(30 / max(2, int(math.sqrt(count)))))
        step_y = max(2, int(20 / max(2, int(math.sqrt(count)))))
        for ox in range(3, 27, step_x):
            for oy in range(3, 17, step_y):
                obs.add((ox, oy))
    return obs

class AStarPathfinder:
    def __init__(self, width: int = 30, height: int = 20):
        self.width = width
        self.height = height

    def heuristic(self, a: Tuple[int, int], b: Tuple[int, int]) -> float:
        """Euclidean distance heuristic."""
        return math.sqrt((a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2)

    def find_path(
        self,
        start: Tuple[int, int],
        goal: Tuple[int, int],
        obstacles: Set[Tuple[int, int]]
    ) -> Dict[str, Any]:
        """Calculates optimal obstacle-avoiding A* path from start to goal."""
        
        # Ensure start and goal within bounds
        start_x = max(0, min(self.width - 1, start[0]))
        start_y = max(0, min(self.height - 1, start[1]))
        goal_x = max(0, min(self.width - 1, goal[0]))
        goal_y = max(0, min(self.height - 1, goal[1]))

        start = (start_x, start_y)
        goal = (goal_x, goal_y)

        if start == goal:
            return {"path": [start], "path_length_m": 0.0, "status": "SUCCESS"}

        open_set = []
        heapq.heappush(open_set, (0, start))

        came_from: Dict[Tuple[int, int], Tuple[int, int]] = {}
        g_score: Dict[Tuple[int, int], float] = {start: 0.0}
        f_score: Dict[Tuple[int, int], float] = {start: self.heuristic(start, goal)}

        # 8-directional movement (includes diagonals)
        directions = [
            (0, 1, 1.0), (1, 0, 1.0), (0, -1, 1.0), (-1, 0, 1.0),
            (1, 1, 1.414), (1, -1, 1.414), (-1, 1, 1.414), (-1, -1, 1.414)
        ]

        found = False
        visited = set()

        while open_set:
            _, current = heapq.heappop(open_set)

            if current in visited:
                continue
            visited.add(current)

            if current == goal:
                found = True
                break

            for dx, dy, cost in directions:
                neighbor = (current[0] + dx, current[1] + dy)

                if not (0 <= neighbor[0] < self.width and 0 <= neighbor[1] < self.height):
                    continue

                if neighbor in obstacles and neighbor != goal:
                    continue

                tentative_g = g_score[current] + cost

                if neighbor not in g_score or tentative_g < g_score[neighbor]:
                    came_from[neighbor] = current
                    g_score[neighbor] = tentative_g
                    f_score[neighbor] = tentative_g + self.heuristic(neighbor, goal)
                    heapq.heappush(open_set, (f_score[neighbor], neighbor))

        if not found:
            # Fallback direct straight path if completely blocked
            return {
                "path": [start, goal],
                "path_length_m": round(self.heuristic(start, goal), 2),
                "status": "PARTIAL_BLOCKED"
            }

        # Reconstruct path
        path = []
        curr = goal
        while curr in came_from:
            path.append(curr)
            curr = came_from[curr]
        path.append(start)
        path.reverse()

        path_len = g_score[goal]

        return {
            "path": path,
            "path_length_m": round(float(path_len), 2),
            "waypoints_count": len(path),
            "status": "SUCCESS"
        }

pathfinder = AStarPathfinder()
