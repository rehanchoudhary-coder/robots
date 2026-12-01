// ─── In-Browser Webots Model Pipeline ──────────────────────────────────────────
import { RobotComponent, robotComponents } from '@/data/robotics';

export interface WebotsRobotModel {
  name: string;
  totalWeightGrams: number;
  totalCurrentDrawmA: number;
  totalCost: number;
  chassisType: string;
  brainModel: string;
  motorCount: number;
  maxTorqueNm: number;
  sensorsAttached: {
    id: string;
    name: string;
    type: 'lidar' | 'ultrasonic' | 'camera' | 'imu' | 'gps' | 'line';
    rangeMeters: number;
  }[];
  batteryCapacitymAh: number;
  batteryVoltage: number;
  protoDefinition: string;
}

export function buildWebotsModelFromBOM(components: RobotComponent[]): WebotsRobotModel {
  const brainComp = components.find((c) => c.category === 'brain');
  const chassisComp = components.find((c) => c.category === 'chassis');
  const motorComps = components.filter((c) => c.category === 'motor');
  const sensorComps = components.filter((c) => c.category === 'sensor');
  const powerComp = components.find((c) => c.category === 'power');

  const totalWeightGrams = components.reduce((sum, c) => sum + (c.weightGrams || 50), 0);
  const totalCurrentDrawmA = components.reduce((sum, c) => sum + (c.currentDrawmA || 20), 0);
  const totalCost = components.reduce((sum, c) => sum + c.price, 0);

  const maxTorqueNm = motorComps.reduce((max, c) => Math.max(max, c.torqueNm || 0.1), 0.1);
  const motorCount = motorComps.length > 0 ? (chassisComp?.id === 'mecanum-platform' ? 4 : 2) : 0;

  let batteryCapacitymAh = 2200;
  let batteryVoltage = 11.1;
  if (powerComp) {
    if (powerComp.id === 'lipo-4s-5000') {
      batteryCapacitymAh = 5000;
      batteryVoltage = 14.8;
    } else if (powerComp.id === 'lipo-3s-2200') {
      batteryCapacitymAh = 2200;
      batteryVoltage = 11.1;
    }
  }

  const sensorsAttached = sensorComps.map((s) => {
    let type: 'lidar' | 'ultrasonic' | 'camera' | 'imu' | 'gps' | 'line' = 'ultrasonic';
    if (s.id.includes('lidar')) type = 'lidar';
    else if (s.id.includes('camera') || s.id.includes('depth')) type = 'camera';
    else if (s.id.includes('imu')) type = 'imu';
    else if (s.id.includes('gps')) type = 'gps';
    else if (s.id.includes('line') || s.id.includes('ir')) type = 'line';

    return {
      id: s.id,
      name: s.name,
      type,
      rangeMeters: s.sensorRangeMeters || 4.0,
    };
  });

  const protoDefinition = `#VRML_SIM Webots PROTO Robot Model
DEF ROBOT_BUILD Robot {
  translation 0 0 0.1
  rotation 0 1 0 0
  children [
    ChassisShape {
      type "${chassisComp ? chassisComp.name : 'Custom Chassis'}"
      mass ${totalWeightGrams / 1000}
    }
    BrainNode {
      mcu "${brainComp ? brainComp.name : 'Generic MCU'}"
    }
    ${sensorsAttached.map((s) => `SensorNode { name "${s.name}" type "${s.type}" }`).join('\n    ')}
  ]
  boundingObject Box { size 0.3 0.25 0.15 }
  physics Physics { density -1 mass ${totalWeightGrams / 1000} }
}`;

  return {
    name: chassisComp ? `${chassisComp.name} Explorer` : 'RoboSim Custom Explorer',
    totalWeightGrams,
    totalCurrentDrawmA,
    totalCost,
    chassisType: chassisComp ? chassisComp.name : 'Standard Chassis',
    brainModel: brainComp ? brainComp.name : 'Base Controller',
    motorCount,
    maxTorqueNm,
    sensorsAttached,
    batteryCapacitymAh,
    batteryVoltage,
    protoDefinition,
  };
}
