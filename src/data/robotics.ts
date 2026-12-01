// ─── Robotics Component Data Layer ───────────────────────────────────────────

export interface RobotComponent {
  id: string;
  name: string;
  category: 'brain' | 'motor' | 'sensor' | 'controller' | 'power' | 'chassis';
  price: number; // in INR (₹)
  performanceImpact: string;
  specs: Record<string, string>;
  rating: number; // 1-5
  description: string;
  // Physical & Electrical Specs for Webots & ML Simulation Engine
  weightGrams: number;
  currentDrawmA: number;
  voltageRange: string;
  torqueNm?: number;
  sensorRangeMeters?: number;
}

export const robotComponents: RobotComponent[] = [
  // ── Brains / Microcontrollers & Dev Boards ──────────────────────────────────
  {
    id: 'esp32-s3',
    name: 'ESP32-S3 Dual-Core MCU',
    category: 'brain',
    price: 1250,
    performanceImpact: 'High Connectivity',
    specs: { 'Clock Speed': '240 MHz', 'RAM': '512 KB', 'WiFi': '802.11 b/g/n', 'Bluetooth': 'BLE 5.0', 'GPIO': '45 pins' },
    rating: 4.5,
    description: 'Dual-core Xtensa processor with native Wi-Fi and Bluetooth. Ideal for IoT robots.',
    weightGrams: 15,
    currentDrawmA: 160,
    voltageRange: '3.3V - 5V',
  },
  {
    id: 'arduino-uno-r3',
    name: 'Arduino Uno R3',
    category: 'brain',
    price: 850,
    performanceImpact: 'Beginner Friendly',
    specs: { 'MCU': 'ATmega328P', 'Clock': '16 MHz', 'SRAM': '2 KB', 'Digital I/O': '14', 'Analog Pins': '6' },
    rating: 4.0,
    description: 'Classic robotics microcontroller board. Simple programming and robust ATmega328P architecture.',
    weightGrams: 25,
    currentDrawmA: 50,
    voltageRange: '7V - 12V',
  },
  {
    id: 'arduino-mega',
    name: 'Arduino Mega 2560',
    category: 'brain',
    price: 2100,
    performanceImpact: 'Maximum I/O',
    specs: { 'Clock Speed': '16 MHz', 'RAM': '8 KB', 'Digital Pins': '54', 'Analog Pins': '16', 'PWM': '15 ch' },
    rating: 4.2,
    description: 'High pin-count microcontroller board. Perfect for complex multi-actuator robotic builds.',
    weightGrams: 37,
    currentDrawmA: 75,
    voltageRange: '7V - 12V',
  },
  {
    id: 'raspberry-pi-4',
    name: 'Raspberry Pi 4B (4GB)',
    category: 'brain',
    price: 4700,
    performanceImpact: 'Full Linux OS',
    specs: { 'CPU': 'Quad-core Cortex-A72', 'RAM': '4 GB', 'USB': '2x USB 3.0', 'Video': 'Dual 4K HDMI', 'GPIO': '40 pins' },
    rating: 4.8,
    description: 'Single-board computer for autonomous robotics. Runs ROS, OpenCV, and AI vision models.',
    weightGrams: 46,
    currentDrawmA: 600,
    voltageRange: '5V (3A)',
  },
  {
    id: 'raspberry-pi-5',
    name: 'Raspberry Pi 5 (8GB)',
    category: 'brain',
    price: 7800,
    performanceImpact: 'High-End AI Compute',
    specs: { 'CPU': 'Quad-core Arm Cortex-A76 @ 2.4GHz', 'RAM': '8 GB LPDDR4X', 'PCIe': '2.0 x1', 'GPIO': '40 pins' },
    rating: 4.9,
    description: 'Next-gen single board computer with 3x compute power. Handles high-speed camera processing.',
    weightGrams: 48,
    currentDrawmA: 900,
    voltageRange: '5V (5A)',
  },
  {
    id: 'teensy-41',
    name: 'Teensy 4.1 ARM Board',
    category: 'brain',
    price: 2700,
    performanceImpact: 'Ultra-Fast Processing',
    specs: { 'Clock Speed': '600 MHz', 'RAM': '1 MB', 'Flash': '8 MB', 'USB': 'High-speed 480 Mbps', 'ADC': '18 ch' },
    rating: 4.7,
    description: 'Blazing-fast ARM Cortex-M7 board for microsecond real-time motor and sensor fusion control.',
    weightGrams: 12,
    currentDrawmA: 100,
    voltageRange: '3.3V - 5.5V',
  },
  {
    id: 'rpi-pico-w',
    name: 'Raspberry Pi Pico W',
    category: 'brain',
    price: 650,
    performanceImpact: 'Affordable Microcontroller',
    specs: { 'Clock Speed': '133 MHz', 'RAM': '264 KB', 'WiFi': '802.11n', 'GPIO': '26 pins', 'ADC': '3 ch' },
    rating: 4.3,
    description: 'Ultra low-cost RP2040 board with built-in Wi-Fi and programmable I/O state machines.',
    weightGrams: 6,
    currentDrawmA: 80,
    voltageRange: '1.8V - 5.5V',
  },

  // ── Motors & Actuators ──────────────────────────────────────────────────────
  {
    id: 'dc-gearmotor',
    name: 'DC Gearmotor 12V 200RPM',
    category: 'motor',
    price: 1000,
    performanceImpact: 'Balanced Wheel Drive',
    specs: { 'RPM': '200 RPM', 'Torque': '1.5 kg·cm', 'Voltage': '12V', 'Current': '300mA stall', 'Shaft': '6mm D-Type' },
    rating: 3.8,
    description: 'Affordable high-torque gearmotor for wheeled mobile platforms and mobile rovers.',
    weightGrams: 150,
    currentDrawmA: 300,
    voltageRange: '6V - 12V',
    torqueNm: 0.15,
  },
  {
    id: 'brushless-dc',
    name: 'Brushless DC Motor (BLDC)',
    category: 'motor',
    price: 3800,
    performanceImpact: 'High Speed & Power',
    specs: { 'Voltage': '12V', 'RPM': '10,000 RPM', 'Torque': '5.1 kg·cm', 'Efficiency': '90%', 'Weight': '120g' },
    rating: 4.7,
    description: 'Brushless motor delivering high efficiency and torque. Ideal for underwater thrusters and drones.',
    weightGrams: 120,
    currentDrawmA: 2500,
    voltageRange: '11.1V - 14.8V',
    torqueNm: 0.50,
  },
  {
    id: 'nema17-stepper',
    name: 'NEMA 17 Stepper Motor',
    category: 'motor',
    price: 1500,
    performanceImpact: 'Precision Position Control',
    specs: { 'Step Angle': '1.8°', 'Holding Torque': '4.5 kg·cm', 'Rated Current': '1.5A', 'Steps/Rev': '200' },
    rating: 4.5,
    description: 'High-precision stepper motor for robotic arms, 3D printers, and CNC platforms.',
    weightGrams: 280,
    currentDrawmA: 1500,
    voltageRange: '12V - 24V',
    torqueNm: 0.44,
  },
  {
    id: 'nema23-stepper',
    name: 'NEMA 23 High Torque Stepper',
    category: 'motor',
    price: 3200,
    performanceImpact: 'Heavy Duty Kinematics',
    specs: { 'Step Angle': '1.8°', 'Holding Torque': '12.5 kg·cm', 'Rated Current': '3.0A', 'Steps/Rev': '200' },
    rating: 4.8,
    description: 'Industrial-grade stepper motor for heavy payloads and factory automation machinery.',
    weightGrams: 650,
    currentDrawmA: 3000,
    voltageRange: '24V - 36V',
    torqueNm: 1.25,
  },
  {
    id: 'servo-sg90',
    name: 'SG90 Micro Servo 9g',
    category: 'motor',
    price: 180,
    performanceImpact: 'Lightweight Actuation',
    specs: { 'Torque': '1.8 kg·cm', 'Speed': '0.10s/60°', 'Voltage': '4.8V', 'Rotation': '180°' },
    rating: 3.5,
    description: 'Compact micro servo motor for steering, lightweight sensor pan-tilt mechanisms, and grippers.',
    weightGrams: 9,
    currentDrawmA: 200,
    voltageRange: '4.8V - 6V',
    torqueNm: 0.18,
  },
  {
    id: 'servo-mg996r',
    name: 'MG996R Metal Gear Servo',
    category: 'motor',
    price: 700,
    performanceImpact: 'High Torque Steering',
    specs: { 'Torque': '11 kg·cm', 'Speed': '0.17s/60°', 'Voltage': '4.8V - 7.2V', 'Gears': 'Full Metal' },
    rating: 4.2,
    description: 'Metal gear servo with high torque capacity. Great for robotic arm joints and rover steering.',
    weightGrams: 55,
    currentDrawmA: 800,
    voltageRange: '4.8V - 7.2V',
    torqueNm: 1.08,
  },

  // ── Sensors & Perception Modules ──────────────────────────────────────────
  {
    id: 'ultrasonic-hcsr04',
    name: 'HC-SR04 Ultrasonic Distance Sensor',
    category: 'sensor',
    price: 250,
    performanceImpact: 'Distance Detection',
    specs: { 'Range': '2cm - 400cm', 'Accuracy': '3mm', 'Measuring Angle': '15°', 'Frequency': '40 kHz' },
    rating: 4.0,
    description: 'Simple sonar sensor for obstacle detection and distance range checks.',
    weightGrams: 10,
    currentDrawmA: 15,
    voltageRange: '5V',
    sensorRangeMeters: 4.0,
  },
  {
    id: 'lidar-ldl06',
    name: 'RPLIDAR A1 360° 2D LiDAR',
    category: 'sensor',
    price: 10000,
    performanceImpact: '360° Environment Mapping',
    specs: { 'Distance Range': '12 meters', 'Scan Rate': '5.5 Hz - 10 Hz', 'Angular Res.': '1°', 'Sample Rate': '8000 pts/s' },
    rating: 4.9,
    description: 'Laser scanner enabling SLAM navigation, real-time map generation, and obstacle avoidance.',
    weightGrams: 170,
    currentDrawmA: 450,
    voltageRange: '5V',
    sensorRangeMeters: 12.0,
  },
  {
    id: 'imu-mpu6050',
    name: 'MPU-6050 6-Axis IMU Sensor',
    category: 'sensor',
    price: 400,
    performanceImpact: 'Balancing & Orientation',
    specs: { 'Gyroscope': '±2000°/s', 'Accelerometer': '±16g', 'Interface': 'I2C', 'ADC': '16-bit' },
    rating: 4.4,
    description: '6-DOF motion sensor combining 3-axis accelerometer and 3-axis gyro for robot balancing.',
    weightGrams: 5,
    currentDrawmA: 5,
    voltageRange: '3.3V - 5V',
    sensorRangeMeters: 0,
  },
  {
    id: 'camera-esp32-cam',
    name: 'ESP32-CAM WiFi Vision Module',
    category: 'sensor',
    price: 850,
    performanceImpact: 'Wireless Vision Stream',
    specs: { 'Sensor': 'OV2640 2MP', 'Resolution': '1600x1200', 'WiFi': '802.11b/g/n', 'Flash': 'Built-in LED' },
    rating: 4.1,
    description: 'Low-cost camera board capable of video streaming over Wi-Fi and basic computer vision.',
    weightGrams: 18,
    currentDrawmA: 180,
    voltageRange: '5V',
    sensorRangeMeters: 8.0,
  },
  {
    id: 'depth-camera-d435',
    name: 'Intel RealSense D435 3D Camera',
    category: 'sensor',
    price: 24000,
    performanceImpact: '3D Stereo Depth Sensing',
    specs: { 'Depth Range': '0.3m - 3m', 'RGB Resolution': '1920x1080', 'Frame Rate': '90 FPS', 'FOV': '87° x 58°' },
    rating: 4.9,
    description: 'Professional stereo depth camera for autonomous navigation and 3D obstacle avoidance.',
    weightGrams: 72,
    currentDrawmA: 700,
    voltageRange: '5V USB 3.0',
    sensorRangeMeters: 3.0,
  },
  {
    id: 'gps-neo6m',
    name: 'NEO-6M GPS Positioning Module',
    category: 'sensor',
    price: 900,
    performanceImpact: 'Global Positioning',
    specs: { 'Accuracy': '2.5 meters', 'Update Rate': '5 Hz', 'Interface': 'UART Serial', 'Antenna': 'Ceramic Patch' },
    rating: 4.2,
    description: 'GPS location module providing latitude, longitude, velocity, and timestamp telemetry.',
    weightGrams: 18,
    currentDrawmA: 45,
    voltageRange: '3.3V - 5V',
    sensorRangeMeters: 50.0,
  },
  {
    id: 'ir-sensor-tcrt5000',
    name: 'TCRT5000 Line Follower Sensor',
    category: 'sensor',
    price: 150,
    performanceImpact: 'Line Tracking',
    specs: { 'Sensing Range': '0.2mm - 15mm', 'Output': 'Digital/Analog', 'Wavelength': '950nm' },
    rating: 3.6,
    description: 'Infrared reflective sensor for floor line tracking and surface contrast detection.',
    weightGrams: 4,
    currentDrawmA: 10,
    voltageRange: '3.3V - 5V',
    sensorRangeMeters: 0.015,
  },

  // ── Motor Drivers & Controllers ─────────────────────────────────────────────
  {
    id: 'motor-driver-l298n',
    name: 'L298N Dual H-Bridge Motor Driver',
    category: 'controller',
    price: 600,
    performanceImpact: 'Dual Motor Power',
    specs: { 'Channels': '2 DC Motors', 'Peak Current': '2A per channel', 'Motor Voltage': '5V - 35V', 'PWM': 'Supported' },
    rating: 4.0,
    description: 'Classic dual H-bridge motor driver module for driving DC motors and 4-wire stepper motors.',
    weightGrams: 30,
    currentDrawmA: 36,
    voltageRange: '5V - 35V',
  },
  {
    id: 'servo-driver-pca9685',
    name: 'PCA9685 16-Channel Servo Driver',
    category: 'controller',
    price: 850,
    performanceImpact: 'Multi-Servo Control',
    specs: { 'Channels': '16 PWM Outputs', 'Resolution': '12-bit', 'Interface': 'I2C Serial', 'Frequency': '24Hz - 1526Hz' },
    rating: 4.6,
    description: 'I2C driver module allowing control of up to 16 servos using just 2 microcontroller pins.',
    weightGrams: 11,
    currentDrawmA: 10,
    voltageRange: '3.3V - 5V Logic',
  },
  {
    id: 'relay-module-4ch',
    name: '4-Channel 5V Relay Module',
    category: 'controller',
    price: 450,
    performanceImpact: 'High Load Switching',
    specs: { 'Channels': '4 Relays', 'Max Load': '10A 250VAC / 10A 30VDC', 'Optocoupler': 'Isolated' },
    rating: 4.1,
    description: 'Optically isolated relay board for controlling high-power actuators, pumps, and lights safely.',
    weightGrams: 60,
    currentDrawmA: 200,
    voltageRange: '5V Logic',
  },
  {
    id: 'stepper-driver-a4988',
    name: 'A4988 Stepper Motor Driver',
    category: 'controller',
    price: 250,
    performanceImpact: 'Microstepping Control',
    specs: { 'Microsteps': 'Up to 1/16', 'Max Current': '2A per coil', 'Protection': 'Thermal Shutdown' },
    rating: 4.2,
    description: 'Compact stepper motor driver with adjustable current control and microstepping modes.',
    weightGrams: 4,
    currentDrawmA: 8,
    voltageRange: '8V - 35V',
  },

  // ── Power Systems & Battery Management ─────────────────────────────────────
  {
    id: 'lipo-3s-2200',
    name: 'LiPo 3S 11.1V 2200mAh Battery',
    category: 'power',
    price: 1900,
    performanceImpact: 'High Energy Density',
    specs: { 'Voltage': '11.1V (3 Cells)', 'Capacity': '2200 mAh', 'Discharge Rate': '30C', 'Connector': 'XT60' },
    rating: 4.5,
    description: 'Lightweight high-discharge Lithium Polymer battery pack for rovers and multirotor robots.',
    weightGrams: 180,
    currentDrawmA: 0,
    voltageRange: '11.1V - 12.6V',
  },
  {
    id: 'lipo-4s-5000',
    name: 'LiPo 4S 14.8V 5000mAh Battery',
    category: 'power',
    price: 4200,
    performanceImpact: 'Extended Duty Cycle',
    specs: { 'Voltage': '14.8V (4 Cells)', 'Capacity': '5000 mAh', 'Discharge Rate': '50C', 'Connector': 'XT90' },
    rating: 4.8,
    description: 'High capacity battery pack engineered for heavy industrial rovers and long-endurance missions.',
    weightGrams: 420,
    currentDrawmA: 0,
    voltageRange: '14.8V - 16.8V',
  },
  {
    id: 'buck-converter-lm2596',
    name: 'LM2596 DC-DC Buck Converter',
    category: 'power',
    price: 350,
    performanceImpact: 'Voltage Step-Down',
    specs: { 'Input Voltage': '4.5V - 40V', 'Output Voltage': '1.25V - 35V Adj', 'Max Current': '3A', 'Efficiency': '92%' },
    rating: 4.3,
    description: 'High efficiency step-down voltage regulator to power 5V microcontrollers from high-voltage battery packs.',
    weightGrams: 15,
    currentDrawmA: 12,
    voltageRange: '4.5V - 40V In',
  },
  {
    id: 'bms-module-3s',
    name: '3S 40A BMS Protection Board',
    category: 'power',
    price: 400,
    performanceImpact: 'Battery Safety Protection',
    specs: { 'Battery Cells': '3S Li-ion/LiPo', 'Continuous Current': '40A', 'Protections': 'Overcharge/Short/Overdischarge' },
    rating: 4.6,
    description: 'Protection circuit board preventing battery overcharge, short circuits, and thermal runaway.',
    weightGrams: 12,
    currentDrawmA: 2,
    voltageRange: '12.6V Max',
  },

  // ── Chassis Platforms & Mechanical Structures ──────────────────────────────
  {
    id: 'tracked-chassis',
    name: 'Aluminum Tracked Tank Chassis',
    category: 'chassis',
    price: 3000,
    performanceImpact: 'All-Terrain Traction',
    specs: { 'Material': 'Anodized Aluminum', 'Motors Included': '2x DC Motors', 'Dimensions': '240x190x80mm', 'Payload': '3.5 kg' },
    rating: 4.4,
    description: 'Heavy duty tracked chassis providing superior grip over rocks, sand, and rough terrain.',
    weightGrams: 850,
    currentDrawmA: 0,
    voltageRange: '6V - 12V Motors',
  },
  {
    id: 'mecanum-platform',
    name: 'Mecanum Wheel Omnidirectional Base',
    category: 'chassis',
    price: 7200,
    performanceImpact: '360° Holonomic Motion',
    specs: { 'Wheels': '4x 80mm Mecanum', 'Frame': 'Aluminum Alloy', 'Motors': '4x Encoders Included', 'Payload': '8.0 kg' },
    rating: 4.9,
    description: 'Holonomic platform allowing lateral, diagonal, and rotational movement without steering turn radius.',
    weightGrams: 1400,
    currentDrawmA: 0,
    voltageRange: '12V Motors',
  },
  {
    id: 'robot-arm-6dof',
    name: '6-DOF Articulated Robotic Arm Base',
    category: 'chassis',
    price: 5500,
    performanceImpact: 'Precision Manipulation',
    specs: { 'Degrees of Freedom': '6 Joints', 'Material': 'Aluminum Alloy', 'Max Reach': '35 cm', 'Payload': '0.5 kg' },
    rating: 4.5,
    description: 'Multi-axis articulated arm frame designed for factory pick-and-place automation simulation.',
    weightGrams: 950,
    currentDrawmA: 0,
    voltageRange: 'N/A Mechanical',
  },
];

// ── Environment Data ─────────────────────────────────────────────────────────

export interface EnvironmentData {
  id: string;
  name: string;
  icon: string;
  color: string;
  frameRange: [number, number];
  metrics: {
    battery: number;
    speed: number;
    durability: number;
    temperature: number;
    signal: number;
  };
  description: string;
  challenges: string[];
}

export const environments: EnvironmentData[] = [
  {
    id: 'standby',
    name: 'Standby Mode',
    icon: '⏸',
    color: '#4F9C8F',
    frameRange: [1, 40],
    metrics: {
      battery: 100,
      speed: 0,
      durability: 100,
      temperature: 22,
      signal: 100,
    },
    description: 'Robot is in standby mode. All systems nominal.',
    challenges: ['System Diagnostics', 'Calibration Check'],
  },
  {
    id: 'mars',
    name: 'Mars Surface',
    icon: '🔴',
    color: '#E85D3A',
    frameRange: [41, 96],
    metrics: {
      battery: 72,
      speed: 45,
      durability: 85,
      temperature: -63,
      signal: 34,
    },
    description: 'Extreme cold, low gravity, iron oxide terrain. Dust storms affect solar charging.',
    challenges: ['Dust Storms', 'Low Gravity (0.38g)', 'Radiation & Freezing Temp'],
  },
  {
    id: 'deepsea',
    name: 'Deep Sea Trench',
    icon: '🌊',
    color: '#1E6F9F',
    frameRange: [97, 144],
    metrics: {
      battery: 58,
      speed: 30,
      durability: 65,
      temperature: 2,
      signal: 12,
    },
    description: 'High hydrostatic pressure, zero sunlight, salt corrosion environment.',
    challenges: ['Crushing Pressure', 'Saltwater Corrosion', 'No GPS / Radio Signals'],
  },
  {
    id: 'factory',
    name: 'Smart Factory',
    icon: '🏭',
    color: '#D4A574',
    frameRange: [145, 192],
    metrics: {
      battery: 95,
      speed: 88,
      durability: 92,
      temperature: 35,
      signal: 98,
    },
    description: 'High-speed industrial floor. Requires obstacle collision avoidance and millimeter accuracy.',
    challenges: ['Dynamic Obstacles', 'Precision Timing', 'Electromagnetic Interference'],
  },
];

// ── Helper: Get Best Value Components for Budget ────────────────────────────

export function getBestValueComponents(budget: number): {
  components: RobotComponent[];
  totalCost: number;
  remaining: number;
} {
  const categories: RobotComponent['category'][] = ['brain', 'motor', 'sensor', 'controller', 'power', 'chassis'];
  const selected: RobotComponent[] = [];
  let totalCost = 0;

  for (const category of categories) {
    // Value score based on rating / price ratio
    const getValueScore = (c: RobotComponent) => (c.price > 0 ? c.rating / c.price : Infinity);

    const available = robotComponents
      .filter((c) => c.category === category && c.price <= budget - totalCost)
      .sort((a, b) => getValueScore(b) - getValueScore(a));

    if (available.length > 0) {
      selected.push(available[0]);
      totalCost += available[0].price;
    }
  }

  return {
    components: selected,
    totalCost,
    remaining: budget - totalCost,
  };
}

// ── Category Metadata ────────────────────────────────────────────────────────

export const categoryMeta: Record<RobotComponent['category'], { label: string; icon: string; color: string }> = {
  brain: { label: 'Brain (MCU)', icon: '🧠', color: '#A78BFA' },
  motor: { label: 'Motors & Actuators', icon: '⚡', color: '#F59E0B' },
  sensor: { label: 'Sensors & Vision', icon: '📡', color: '#3B82F6' },
  controller: { label: 'Controllers & Drivers', icon: '🎛️', color: '#10B981' },
  power: { label: 'Power & Battery', icon: '🔋', color: '#EF4444' },
  chassis: { label: 'Chassis & Mechanical', icon: '🤖', color: '#8B5CF6' },
};
