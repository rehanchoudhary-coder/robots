from typing import Dict, Any, List, Optional
from backend.database.repository import repository
from backend.models.schemas import ComponentItem

class ConfigurationManager:
    """
    Manages the 3 distinct Budget Configurations (Low, Medium, High).
    Computes programmatic costs, battery capacities, payload specs,
    motor power, and retrieves verified datasheets.
    """

    def __init__(self):
        pass

    def get_budget_configurations(self) -> Dict[str, Dict[str, Any]]:
        all_comps = {c.id: c for c in repository.get_all_components()}

        # 1. Low Budget Config (~₹5,000 - ₹10,000)
        # 2WD Acrylic rover with Arduino Uno, DC gearmotors, L298N, 18650 Li-ion pack, HC-SR04 sonar, HC-05 Bluetooth
        low_ids = [
            "arduino-uno-r3", "acrylic-2wd", "dc-gearmotor-12v", "l298n",
            "liion-18650-pack", "hcsr04", "hc-05", "lm2596"
        ]
        low_comps = [all_comps[cid] for cid in low_ids if cid in all_comps]

        # 2. Medium Budget Config (~₹18,000 - ₹25,000)
        # Tracked Rover with ESP32-S3 + Raspberry Pi 4B, TB6612FNG driver, LiPo 3S, ESP32-CAM, MPU6050, BMS-3S
        med_ids = [
            "esp32-s3", "raspberry-pi-4b", "tracked-chassis", "tb6612fng",
            "dc-gearmotor-12v", "lipo-3s", "hcsr04", "mpu6050",
            "esp32-cam", "lm2596", "bms-3s", "oled-096"
        ]
        med_comps = [all_comps[cid] for cid in med_ids if cid in all_comps]

        # 3. High Budget Config (~₹45,000 - ₹60,000)
        # Industrial Autonomous Research Rover with Raspberry Pi 5, 360° RPLIDAR A1, Intel RealSense D435, 350W BLDC, Cytron 13A, 4S LiPo, BNO055, LoRa SX1278
        high_ids = [
            "raspberry-pi-5", "esp32-s3", "tracked-chassis", "bldc-motor-350w",
            "cytron-13a", "lipo-4s", "rplidar-a1", "realsense-d435",
            "bno055", "neo-6m", "sx1278-lora", "lm2596", "bms-3s"
        ]
        high_comps = [all_comps[cid] for cid in high_ids if cid in all_comps]

        configs = {
            "low_budget": {
                "id": "low_budget",
                "tier": "Low-Budget (Entry / Educational)",
                "category": "Educational Rover",
                "target_budget": 10000.0,
                "total_cost": sum(c.price for c in low_comps),
                "components": low_comps,
                "components_count": len(low_comps),
                "battery_capacity_wh": 18.5, # 7.4V 2500mAh Li-ion
                "max_speed_mps": 0.45,
                "payload_capacity_kg": 1.2,
                "sensor_range_m": 4.0, # HC-SR04 sonar limit
                "chassis_type": "2WD Acrylic Differential",
                "controller": "Arduino Uno R3 (ATmega328P 16MHz)",
                "perception": "HC-SR04 Ultrasonic Sonar",
                "telemetry": "HC-05 Bluetooth (10m indoor range)",
                "description": "Economical 2WD rover designed for indoor educational transit on smooth linoleum floors with basic obstacle avoidance.",
                "suitability_agriculture": 35.0,
                "suitability_hospital": 68.0
            },
            "medium_budget": {
                "id": "medium_budget",
                "tier": "Medium-Budget (Semi-Autonomous Rover)",
                "category": "Semi-Autonomous Rover",
                "target_budget": 25000.0,
                "total_cost": sum(c.price for c in med_comps),
                "components": med_comps,
                "components_count": len(med_comps),
                "battery_capacity_wh": 33.3, # 11.1V 3000mAh 3S LiPo
                "max_speed_mps": 0.85,
                "payload_capacity_kg": 4.5,
                "sensor_range_m": 8.0, # ESP32-CAM + Sonar + MPU6050
                "chassis_type": "Tracked Tank Tread Chassis",
                "controller": "Raspberry Pi 4B (Quad-Core 1.5GHz) + ESP32-S3 Real-Time MCU",
                "perception": "ESP32-CAM Vision + Ultrasonic + 6-DOF IMU",
                "telemetry": "Dual-Band Wi-Fi 2.4/5GHz + BLE 5.0",
                "description": "Balanced tracked rover pairing SBC edge computing with real-time motor control, ideal for indoor facility delivery and moderate terrain.",
                "suitability_agriculture": 65.0,
                "suitability_hospital": 92.0
            },
            "high_budget": {
                "id": "high_budget",
                "tier": "High-Budget (Industrial Autonomous Research)",
                "category": "Industrial Autonomous Research",
                "target_budget": 60000.0,
                "total_cost": sum(c.price for c in high_comps),
                "components": high_comps,
                "components_count": len(high_comps),
                "battery_capacity_wh": 74.0, # 14.8V 5000mAh 4S LiPo
                "max_speed_mps": 1.40,
                "payload_capacity_kg": 15.0,
                "sensor_range_m": 12.0, # Slamtec RPLIDAR A1 360° + Intel RealSense D435
                "chassis_type": "Heavy-Duty Tracked Aluminum Chassis",
                "controller": "Raspberry Pi 5 (Quad-Core 2.4GHz) + High-Performance Co-processor",
                "perception": "360° 12m LiDAR + RealSense D435 Depth Camera + BNO055 9-DOF IMU",
                "telemetry": "SX1278 LoRa 433MHz Long Range (3km+) + Wi-Fi / GPS",
                "description": "High-performance autonomous rover equipped with 350W brushless DC powertrain, 360° laser scanning, 3D depth perception, and kilometer-range LoRa telemetry.",
                "suitability_agriculture": 95.0,
                "suitability_hospital": 78.0
            }
        }
        return configs

    def get_configuration(self, config_id: str) -> Optional[Dict[str, Any]]:
        configs = self.get_budget_configurations()
        return configs.get(config_id)

configuration_manager = ConfigurationManager()
