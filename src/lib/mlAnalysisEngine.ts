// ─── Machine Learning Telemetry & Environment Analysis Engine ────────────────
import { RobotComponent, robotComponents } from '@/data/robotics';
import { WebotsRobotModel } from './webotsPipeline';

export interface MLPerformanceReport {
  obstacleAvoidanceScore: number; // 0 - 100
  navigationAccuracyScore: number; // 0 - 100
  stabilityScore: number; // 0 - 100
  powerEfficiencyScore: number; // 0 - 100
  overallScore: number; // 0 - 100
  batteryLifeMinutes: number;
  weightToTorqueRatio: number;
  diagnostics: {
    status: 'pass' | 'warning' | 'critical';
    category: string;
    message: string;
    suggestedComponentId?: string;
  }[];
  recommendationsHTML: string;
}

export function evaluateRobotMLPerformance(
  model: WebotsRobotModel,
  environmentId: string
): MLPerformanceReport {
  const hasLidar = model.sensorsAttached.some((s) => s.type === 'lidar');
  const hasCamera = model.sensorsAttached.some((s) => s.type === 'camera');
  const hasSonar = model.sensorsAttached.some((s) => s.type === 'ultrasonic');
  const hasIMU = model.sensorsAttached.some((s) => s.type === 'imu');
  const hasGPS = model.sensorsAttached.some((s) => s.type === 'gps');

  // 1. Obstacle Avoidance Score
  let obstacleAvoidanceScore = 40;
  if (hasLidar) obstacleAvoidanceScore += 50;
  else if (hasCamera) obstacleAvoidanceScore += 35;
  else if (hasSonar) obstacleAvoidanceScore += 25;
  obstacleAvoidanceScore = Math.min(98, obstacleAvoidanceScore);

  // 2. Navigation Accuracy Score
  let navigationAccuracyScore = 35;
  if (hasGPS) navigationAccuracyScore += 30;
  if (hasIMU) navigationAccuracyScore += 25;
  if (hasLidar || hasCamera) navigationAccuracyScore += 10;
  navigationAccuracyScore = Math.min(99, navigationAccuracyScore);

  // 3. Stability & Torque Score
  const weightKg = model.totalWeightGrams / 1000;
  const torqueNm = model.maxTorqueNm;
  const weightToTorqueRatio = Number((weightKg / (torqueNm || 0.1)).toFixed(2));
  
  let stabilityScore = 85;
  if (weightToTorqueRatio > 10) stabilityScore -= 30; // motor underpowered for weight
  else if (weightToTorqueRatio > 5) stabilityScore -= 15;
  if (hasIMU) stabilityScore += 10;
  stabilityScore = Math.max(25, Math.min(98, stabilityScore));

  // 4. Power & Battery Consumption
  const totalCurrentAmps = model.totalCurrentDrawmA / 1000;
  const batteryCapAh = model.batteryCapacitymAh / 1000;
  const batteryLifeHours = totalCurrentAmps > 0 ? (batteryCapAh * 0.8) / totalCurrentAmps : 10;
  const batteryLifeMinutes = Math.round(batteryLifeHours * 60);

  let powerEfficiencyScore = Math.min(98, Math.max(30, Math.round((batteryLifeMinutes / 120) * 100)));

  // Environment Impact penalty
  if (environmentId === 'mars') {
    obstacleAvoidanceScore = Math.round(obstacleAvoidanceScore * 0.9); // dust penalty
    powerEfficiencyScore = Math.round(powerEfficiencyScore * 0.85); // cold temp battery penalty
  } else if (environmentId === 'deepsea') {
    navigationAccuracyScore = Math.round(navigationAccuracyScore * 0.4); // no GPS underwater
    powerEfficiencyScore = Math.round(powerEfficiencyScore * 0.75); // thruster resistance
  } else if (environmentId === 'factory') {
    stabilityScore = Math.min(99, stabilityScore + 5);
  }

  const overallScore = Math.round(
    (obstacleAvoidanceScore * 0.3) +
    (navigationAccuracyScore * 0.25) +
    (stabilityScore * 0.25) +
    (powerEfficiencyScore * 0.2)
  );

  // Build Diagnostic Alerts & Recommendations strictly constrained to Website Catalog
  const diagnostics: MLPerformanceReport['diagnostics'] = [];
  let recsHTML = '';

  if (!hasLidar && obstacleAvoidanceScore < 85) {
    const lidarCatalogItem = robotComponents.find((c) => c.id === 'lidar-ldl06');
    diagnostics.push({
      status: 'warning',
      category: 'Obstacle Detection',
      message: 'Sonar/Camera range is limited in dense terrain. Upgrade to 360° LiDAR.',
      suggestedComponentId: 'lidar-ldl06',
    });
    if (lidarCatalogItem) {
      recsHTML += `<li><b>Obstacle Detection Upgrade:</b> Switch to <code class="text-[#4F9C8F]">${lidarCatalogItem.name}</code> (₹${lidarCatalogItem.price}) for 360° laser range scanning.</li>`;
    }
  }

  if (weightToTorqueRatio > 6) {
    const highTorqueMotor = robotComponents.find((c) => c.id === 'brushless-dc' || c.id === 'nema17-stepper');
    diagnostics.push({
      status: 'warning',
      category: 'Kinematics & Torque',
      message: `Chassis weight (${weightKg.toFixed(2)}kg) is high relative to motor torque. Risk of stalled movement.`,
      suggestedComponentId: highTorqueMotor?.id,
    });
    if (highTorqueMotor) {
      recsHTML += `<li><b>Motor Torque Upgrade:</b> Replace low-torque motors with <code class="text-[#D4A574]">${highTorqueMotor.name}</code> (₹${highTorqueMotor.price}) to boost traction.</li>`;
    }
  }

  if (batteryLifeMinutes < 60) {
    const highCapBattery = robotComponents.find((c) => c.id === 'lipo-4s-5000');
    diagnostics.push({
      status: 'critical',
      category: 'Battery Endurance',
      message: `Estimated battery runtime is only ${batteryLifeMinutes} mins under full payload load.`,
      suggestedComponentId: highCapBattery?.id,
    });
    if (highCapBattery) {
      recsHTML += `<li><b>Power Pack Boost:</b> Upgrade to <code class="text-red-400">${highCapBattery.name}</code> (₹${highCapBattery.price}) for extended mission endurance.</li>`;
    }
  }

  if (!hasIMU) {
    const imuCatalogItem = robotComponents.find((c) => c.id === 'imu-mpu6050');
    diagnostics.push({
      status: 'pass',
      category: 'Balancing',
      message: 'Consider adding 6-axis IMU for gyroscope stability on rough inclines.',
      suggestedComponentId: imuCatalogItem?.id,
    });
    if (imuCatalogItem) {
      recsHTML += `<li><b>Orientation Sensor:</b> Add <code class="text-[#3B82F6]">${imuCatalogItem.name}</code> (₹${imuCatalogItem.price}) for roll/pitch incline feedback.</li>`;
    }
  }

  if (!recsHTML) {
    recsHTML = `<li><b>All Systems Optimal:</b> Your current hardware build passed all ML telemetry tests with a high efficiency score of ${overallScore}/100!</li>`;
  }

  return {
    obstacleAvoidanceScore,
    navigationAccuracyScore,
    stabilityScore,
    powerEfficiencyScore,
    overallScore,
    batteryLifeMinutes,
    weightToTorqueRatio,
    diagnostics,
    recommendationsHTML: recsHTML,
  };
}
