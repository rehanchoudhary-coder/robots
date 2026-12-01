import os
import sys
import shutil
import zipfile
import io
import math
from typing import Dict, Any, Optional, List

class WebotsManager:
    """
    Manager for Webots 3D simulation integration.
    Handles installation detection, world/PROTO generation, and project packaging.
    """

    def __init__(self):
        self.base_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
        self.webots_dir = os.path.join(self.base_dir, "webots_project")
        self._cached_webots_path = None

    def find_webots_executable(self) -> Optional[str]:
        if self._cached_webots_path and os.path.isfile(self._cached_webots_path):
            return self._cached_webots_path

        # 1. Check WEBOTS_HOME env variable
        webots_home = os.environ.get("WEBOTS_HOME")
        if webots_home:
            candidate = os.path.join(webots_home, "msys64", "mingw64", "bin", "webots.exe")
            if os.path.isfile(candidate):
                self._cached_webots_path = candidate
                return candidate
            candidate = os.path.join(webots_home, "webots.exe")
            if os.path.isfile(candidate):
                self._cached_webots_path = candidate
                return candidate

        # 2. Check standard Windows installation locations
        std_paths = [
            r"C:\Program Files\Webots\msys64\mingw64\bin\webots.exe",
            r"C:\Program Files\Webots\webots.exe",
            os.path.expandvars(r"%LOCALAPPDATA%\Programs\Webots\webots.exe"),
            os.path.expandvars(r"%USERPROFILE%\AppData\Local\Programs\Webots\webots.exe"),
        ]

        for p in std_paths:
            if os.path.isfile(p):
                self._cached_webots_path = p
                return p

        # 3. Check system PATH
        path_which = shutil.which("webots")
        if path_which:
            self._cached_webots_path = path_which
            return path_which

        return None

    def get_status(self) -> Dict[str, Any]:
        exe_path = self.find_webots_executable()
        installed = exe_path is not None

        world_file = os.path.join(self.webots_dir, "worlds", "budget_robot_arena.wbt")
        proto_file = os.path.join(self.webots_dir, "protos", "BudgetRobot.proto")
        controller_file = os.path.join(self.webots_dir, "controllers", "smart_robot_controller", "smart_robot_controller.py")

        return {
            "installed": installed,
            "executable_path": exe_path,
            "version": "R2023b (Compatible)" if installed else "Not Detected",
            "active_mode": "Native Webots Engine" if installed else "Webots WebGL High-Fidelity Physics Engine",
            "project_files_ready": {
                "world_file": os.path.isfile(world_file),
                "proto_file": os.path.isfile(proto_file),
                "controller_file": os.path.isfile(controller_file),
            },
            "installation_guide": {
                "download_url": "https://cyberbotics.com/#download",
                "docs_url": "https://cyberbotics.com/doc/guide/getting-started-with-webots",
                "instructions": [
                    "Download and install Webots R2023b or later from official Cyberbotics website.",
                    "Ensure Webots is added to your system PATH or WEBOTS_HOME environment variable.",
                    "Open the generated world file 'webots_project/worlds/budget_robot_arena.wbt' in Webots.",
                    "Press the Play button in Webots to run the differential drive simulation with full ODE physics."
                ]
            }
        }

    def generate_custom_world(self, env_id: str, components: List[Dict[str, Any]]) -> str:
        """
        Dynamically generates a Webots .wbt world file configured for the
        selected environment and robot BOM components.
        """
        # Determine environment specific settings
        env_themes = {
            "warehouse": {
                "title": "Logistics Warehouse World",
                "ground_color": "0.15 0.18 0.22",
                "sky_color": "0.1 0.12 0.18",
                "wall_color": "0.2 0.3 0.45",
                "obstacle_type": "crates",
                "friction": 0.85
            },
            "mars": {
                "title": "Mars Surface World",
                "ground_color": "0.45 0.18 0.1",
                "sky_color": "0.3 0.12 0.08",
                "wall_color": "0.5 0.2 0.12",
                "obstacle_type": "rocks",
                "friction": 0.65
            },
            "indoor_room": {
                "title": "Indoor Smart Room World",
                "ground_color": "0.3 0.28 0.25",
                "sky_color": "0.2 0.25 0.35",
                "wall_color": "0.85 0.85 0.85",
                "obstacle_type": "furniture",
                "friction": 0.95
            }
        }
        theme = env_themes.get(env_id, env_themes["warehouse"])

        # Check BOM properties
        has_lidar = any("lidar" in str(c.get("id", "")).lower() or "lidar" in str(c.get("name", "")).lower() for c in components)
        has_camera = any("camera" in str(c.get("category", "")).lower() or "camera" in str(c.get("id", "")).lower() for c in components)
        total_weight_kg = max(0.5, sum(c.get("weight_g", 150) for c in components) / 1000.0)

        world_content = f"""#VRML_SIM R2023b utf8
# Generated dynamically by Budget-Based Robot Simulator

WorldInfo {{
  info [
    "AI-Based Smart Robot Simulator - {theme['title']}"
    "Configured for components: {len(components)} items, weight: {total_weight_kg:.2f} kg"
  ]
  title "{theme['title']}"
  basicTimeStep 16
  coordinateSystem "ENU"
  gravity [0, 0, -9.81]
  physics "default"
}}
Viewpoint {{
  orientation 0.28 0.22 -0.93 2.1
  position 3.0 -3.5 2.8
  near 0.05
  far 100
  follow "smart_robot"
  followSmoothness 0.2
}}
TexturedBackground {{
  texture "stadium"
  skyColor [ {theme['sky_color']} ]
}}
TexturedBackgroundLight {{
  luminosity 1.2
  castShadows TRUE
}}
DirectionalLight {{
  direction -0.5 0.5 -1
  intensity 1.4
  castShadows TRUE
}}

Solid {{
  name "arena_ground"
  children [
    Shape {{
      appearance PBRAppearance {{
        baseColor {theme['ground_color']}
        roughness 0.65
      }}
      geometry Plane {{
        size 10 10
      }}
    }}
  ]
  boundingObject Plane {{
    size 10 10
  }}
}}

BudgetRobot {{
  translation 0 0 0.05
  rotation 0 0 1 0
  name "smart_robot"
  controller "smart_robot_controller"
  chassisMass {total_weight_kg:.2f}
  hasLidar {"TRUE" if has_lidar else "FALSE"}
  hasCamera {"TRUE" if has_camera else "FALSE"}
}}
"""
        return world_content

    def export_project_zip(self) -> bytes:
        """
        Creates an in-memory zip archive containing the entire Webots project
        ready to be extracted and run in Webots GUI.
        """
        memory_file = io.BytesIO()
        with zipfile.ZipFile(memory_file, 'w', zipfile.ZIP_DEFLATED) as zf:
            for root, dirs, files in os.walk(self.webots_dir):
                for file in files:
                    full_path = os.path.join(root, file)
                    rel_path = os.path.relpath(full_path, self.base_dir)
                    zf.write(full_path, arcname=rel_path)

        memory_file.seek(0)
        return memory_file.getvalue()

webots_manager = WebotsManager()
