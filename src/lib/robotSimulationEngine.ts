/**
 * Robosim Physics, Navigation & Dynamic Rating Engine
 * ----------------------------------------------------
 * Provides:
 * 1. Independent per-robot kinematic and navigation state
 * 2. Obstacle-aware A* waypoint planning & local reactive avoidance
 * 3. Continuous delta-time physics step (positions, sensors, battery)
 * 4. Dynamic 5-component live performance scoring:
 *    Rating = 0.25 * Nav + 0.25 * Safety + 0.20 * Goal + 0.15 * Stability + 0.15 * Energy
 */

export interface Vec2D {
  x: number;
  z: number;
}

export interface ObstacleObj {
  x: number;
  z: number;
  radius: number;
  label?: string;
}

export interface ScoreBreakdown {
  navigation: number;      // 0-100 (Progress vs Distance)
  safety: number;          // 0-100 (Collision penalty & near misses)
  goalProgress: number;    // 0-100 (Proximity to destination)
  stability: number;       // 0-100 (Heading smoothness / oscillation)
  energyEfficiency: number;// 0-100 (Battery consumed relative to progress)
  composite: number;       // 0-100 Weighted Total
  isWarmup: boolean;
  statusLabel: string;
}

export interface RobotState {
  id: string;
  name: string;
  colorHex: string;
  trailColorHex: string;

  // Kinematic state
  x: number;
  z: number;
  yaw: number;
  linearSpeed: number;
  angularSpeed: number;
  leftWheelRpm: number;
  rightWheelRpm: number;
  wheelRotationAngle: number;

  // Physical specifications (from components/BOM)
  maxLinearSpeed: number;
  maxTurnRate: number;
  sensorMaxRange: number;
  batteryCapacityMah: number;
  powerDrawMw: number;
  chassisMassKg: number;

  // Navigation targets & history
  startPos: Vec2D;
  goalPos: Vec2D;
  waypoints: Vec2D[];
  currentWaypointIndex: number;
  pathHistory: Vec2D[];
  distanceTravelled: number;
  initialDistanceToGoal: number;

  // Sensor raycast readings (cm)
  sensors: {
    front: number;
    frontLeft: number;
    frontRight: number;
    left: number;
    right: number;
  };

  // Metrics & telemetry counters
  batteryPct: number;
  collisionCount: number;
  nearMissCount: number;
  avoidanceEventCount: number;
  headingChangeAccumulator: number;
  lastYaw: number;
  isGoalReached: boolean;
  hasCollisionWarning: boolean;

  // Live scoring state
  score: ScoreBreakdown;
  scoreHistory: Array<{ timeSec: number; score: number }>;
}

// ── A* Grid Path Planning ──────────────────────────────────────────────────────

interface AStarNode {
  x: number;
  z: number;
  g: number;
  h: number;
  f: number;
  parent?: AStarNode;
}

export function planAStarWaypoints(
  start: Vec2D,
  goal: Vec2D,
  obstacles: ObstacleObj[],
  arenaRadius: number = 4.5,
  gridResolution: number = 0.5
): Vec2D[] {
  const quantize = (v: number) => Math.round(v / gridResolution) * gridResolution;
  const key = (x: number, z: number) => `${quantize(x).toFixed(1)},${quantize(z).toFixed(1)}`;

  const isBlocked = (x: number, z: number) => {
    if (Math.abs(x) > arenaRadius || Math.abs(z) > arenaRadius) return true;
    for (const obs of obstacles) {
      const dist = Math.hypot(x - obs.x, z - obs.z);
      if (dist < obs.radius + 0.42) return true; // Safety inflation bubble
    }
    return false;
  };

  const heuristic = (x1: number, z1: number, x2: number, z2: number) =>
    Math.hypot(x1 - x2, z1 - z2);

  const startNode: AStarNode = {
    x: quantize(start.x),
    z: quantize(start.z),
    g: 0,
    h: heuristic(start.x, start.z, goal.x, goal.z),
    f: heuristic(start.x, start.z, goal.x, goal.z),
  };

  const openList: AStarNode[] = [startNode];
  const openMap = new Map<string, AStarNode>();
  openMap.set(key(startNode.x, startNode.z), startNode);

  const closedSet = new Set<string>();
  const goalQuantX = quantize(goal.x);
  const goalQuantZ = quantize(goal.z);

  const directions = [
    { dx: gridResolution, dz: 0 },
    { dx: -gridResolution, dz: 0 },
    { dx: 0, dz: gridResolution },
    { dx: 0, dz: -gridResolution },
    { dx: gridResolution, dz: gridResolution },
    { dx: -gridResolution, dz: gridResolution },
    { dx: gridResolution, dz: -gridResolution },
    { dx: -gridResolution, dz: -gridResolution },
  ];

  let iterations = 0;
  const maxIterations = 600;

  while (openList.length > 0 && iterations < maxIterations) {
    iterations++;

    // Find node with lowest f
    let bestIndex = 0;
    for (let i = 1; i < openList.length; i++) {
      if (openList[i].f < openList[bestIndex].f) bestIndex = i;
    }

    const current = openList.splice(bestIndex, 1)[0];
    const currKey = key(current.x, current.z);
    openMap.delete(currKey);
    closedSet.add(currKey);

    // Goal reached check
    if (Math.hypot(current.x - goalQuantX, current.z - goalQuantZ) <= gridResolution * 1.5) {
      const path: Vec2D[] = [];
      let temp: AStarNode | undefined = current;
      while (temp) {
        path.push({ x: temp.x, z: temp.z });
        temp = temp.parent;
      }
      path.reverse();
      path.push(goal);
      return path;
    }

    for (const dir of directions) {
      const nx = quantize(current.x + dir.dx);
      const nz = quantize(current.z + dir.dz);
      const neighborKey = key(nx, nz);

      if (closedSet.has(neighborKey) || isBlocked(nx, nz)) continue;

      const moveCost = Math.hypot(dir.dx, dir.dz);
      const tentativeG = current.g + moveCost;

      let neighbor = openMap.get(neighborKey);
      if (!neighbor) {
        neighbor = {
          x: nx,
          z: nz,
          g: tentativeG,
          h: heuristic(nx, nz, goal.x, goal.z),
          f: tentativeG + heuristic(nx, nz, goal.x, goal.z),
          parent: current,
        };
        openList.push(neighbor);
        openMap.set(neighborKey, neighbor);
      } else if (tentativeG < neighbor.g) {
        neighbor.g = tentativeG;
        neighbor.f = tentativeG + neighbor.h;
        neighbor.parent = current;
      }
    }
  }

  // Fallback: Direct waypoints if search exhausted
  return [start, goal];
}

// ── Robot State Initializer ────────────────────────────────────────────────────

export function createRobotInstance(
  id: string,
  name: string,
  colorHex: string,
  trailColorHex: string,
  startPos: Vec2D,
  goalPos: Vec2D,
  obstacles: ObstacleObj[],
  options?: {
    maxSpeed?: number;
    sensorRangeM?: number;
    batteryMah?: number;
    powerMw?: number;
    massKg?: number;
  }
): RobotState {
  const maxSpeed = options?.maxSpeed ?? 1.1;
  const sensorMaxRange = options?.sensorRangeM ?? 4.0;
  const batteryCapacityMah = options?.batteryMah ?? 2200;
  const powerDrawMw = options?.powerMw ?? 2800;
  const chassisMassKg = options?.massKg ?? 1.2;

  // Plan unique independent route for this robot
  const waypoints = planAStarWaypoints(startPos, goalPos, obstacles);

  // Compute initial yaw pointing towards first waypoint
  const firstTarget = waypoints[1] || goalPos;
  const initialYaw = Math.atan2(firstTarget.z - startPos.z, firstTarget.x - startPos.x);
  const initialDist = Math.hypot(goalPos.x - startPos.x, goalPos.z - startPos.z);

  return {
    id,
    name,
    colorHex,
    trailColorHex,
    x: startPos.x,
    z: startPos.z,
    yaw: initialYaw,
    linearSpeed: 0,
    angularSpeed: 0,
    leftWheelRpm: 0,
    rightWheelRpm: 0,
    wheelRotationAngle: 0,
    maxLinearSpeed: maxSpeed,
    maxTurnRate: 2.2,
    sensorMaxRange,
    batteryCapacityMah,
    powerDrawMw,
    chassisMassKg,
    startPos,
    goalPos,
    waypoints,
    currentWaypointIndex: 0,
    pathHistory: [{ x: startPos.x, z: startPos.z }],
    distanceTravelled: 0,
    initialDistanceToGoal: initialDist > 0.1 ? initialDist : 5.0,
    sensors: {
      front: 400,
      frontLeft: 400,
      frontRight: 400,
      left: 400,
      right: 400,
    },
    batteryPct: 100,
    collisionCount: 0,
    nearMissCount: 0,
    avoidanceEventCount: 0,
    headingChangeAccumulator: 0,
    lastYaw: initialYaw,
    isGoalReached: false,
    hasCollisionWarning: false,
    score: {
      navigation: 100,
      safety: 100,
      goalProgress: 0,
      stability: 100,
      energyEfficiency: 100,
      composite: 70,
      isWarmup: true,
      statusLabel: 'Initializing System',
    },
    scoreHistory: [{ timeSec: 0, score: 70 }],
  };
}

// ── Live Physics & Kinematics Update ───────────────────────────────────────────

export function stepRobotPhysics(
  robot: RobotState,
  obstacles: ObstacleObj[],
  elapsedSimSeconds: number,
  dt: number,
  speedMultiplier: number = 1
): void {
  const effectiveDt = dt * speedMultiplier;
  if (effectiveDt <= 0) return;

  // 1. Raycast Obstacles using 5 Distance Sensor Beams
  const sensorAngles = {
    front: 0,
    frontLeft: -0.45,
    frontRight: 0.45,
    left: -1.3,
    right: 1.3,
  };

  const castRay = (angleOffset: number) => {
    const rayAngle = robot.yaw + angleOffset;
    const rayDirX = Math.cos(rayAngle);
    const rayDirZ = Math.sin(rayAngle);
    let minRange = robot.sensorMaxRange;

    // Check against all obstacles
    for (const obs of obstacles) {
      const toObsX = obs.x - robot.x;
      const toObsZ = obs.z - robot.z;
      const proj = toObsX * rayDirX + toObsZ * rayDirZ;
      if (proj > 0 && proj < minRange) {
        const perpDist = Math.abs(toObsX * (-rayDirZ) + toObsZ * rayDirX);
        if (perpDist < obs.radius + 0.18) {
          minRange = Math.min(minRange, Math.max(0.1, proj - obs.radius));
        }
      }
    }

    // Check arena boundary walls (-4.6 to +4.6)
    const bounds = 4.6;
    if (rayDirX > 0) minRange = Math.min(minRange, (bounds - robot.x) / rayDirX);
    else if (rayDirX < 0) minRange = Math.min(minRange, (-bounds - robot.x) / rayDirX);

    if (rayDirZ > 0) minRange = Math.min(minRange, (bounds - robot.z) / rayDirZ);
    else if (rayDirZ < 0) minRange = Math.min(minRange, (-bounds - robot.z) / rayDirZ);

    return Math.max(0.05, minRange);
  };

  const frontM = castRay(sensorAngles.front);
  const flM = castRay(sensorAngles.frontLeft);
  const frM = castRay(sensorAngles.frontRight);
  const leftM = castRay(sensorAngles.left);
  const rightM = castRay(sensorAngles.right);

  robot.sensors.front = Math.round(frontM * 100);
  robot.sensors.frontLeft = Math.round(flM * 100);
  robot.sensors.frontRight = Math.round(frM * 100);
  robot.sensors.left = Math.round(leftM * 100);
  robot.sensors.right = Math.round(rightM * 100);

  // Check collision & near-miss proximity
  const minObstacleDist = Math.min(frontM, flM, frM, leftM, rightM);
  if (minObstacleDist < 0.28) {
    robot.collisionCount += 1;
    robot.hasCollisionWarning = true;
  } else if (minObstacleDist < 0.65) {
    robot.nearMissCount += 1;
    robot.hasCollisionWarning = true;
  } else {
    robot.hasCollisionWarning = false;
  }

  // 2. Target Waypoint Navigation
  const waypoints = robot.waypoints;
  let target = robot.goalPos;

  if (waypoints.length > 0 && robot.currentWaypointIndex < waypoints.length) {
    const wp = waypoints[robot.currentWaypointIndex];
    const distToWp = Math.hypot(wp.x - robot.x, wp.z - robot.z);
    if (distToWp < 0.45 && robot.currentWaypointIndex < waypoints.length - 1) {
      robot.currentWaypointIndex++;
    }
    target = waypoints[robot.currentWaypointIndex];
  }

  const distToFinalGoal = Math.hypot(robot.goalPos.x - robot.x, robot.goalPos.z - robot.z);
  if (distToFinalGoal < 0.35) {
    robot.isGoalReached = true;
  }

  // 3. Kinematic Steering (Goal Vector + Repulsive Obstacle Vectors)
  const toTargetX = target.x - robot.x;
  const toTargetZ = target.z - robot.z;
  const targetAngle = Math.atan2(toTargetZ, toTargetX);

  let angleDiff = targetAngle - robot.yaw;
  while (angleDiff > Math.PI) angleDiff -= Math.PI * 2;
  while (angleDiff < -Math.PI) angleDiff += Math.PI * 2;

  let desiredTurn = angleDiff * 2.2;
  let desiredSpeed = robot.maxLinearSpeed;

  // Local Reactive Obstacle Avoidance
  if (frontM < 0.75 || flM < 0.65 || frM < 0.65) {
    robot.avoidanceEventCount += 1;
    desiredSpeed = robot.maxLinearSpeed * 0.3;
    // Turn away from closer side
    if (flM < frM) {
      desiredTurn = 2.4; // Turn right
    } else {
      desiredTurn = -2.4; // Turn left
    }
  } else if (frontM < 1.4) {
    desiredSpeed = robot.maxLinearSpeed * 0.65;
    desiredTurn += (flM < frM ? 1.4 : -1.4);
  }

  if (robot.isGoalReached) {
    desiredSpeed = 0;
    desiredTurn = 0;
  }

  // Clamp turn rate & acceleration
  const turnRate = Math.max(-robot.maxTurnRate, Math.min(robot.maxTurnRate, desiredTurn));
  robot.angularSpeed = turnRate;
  robot.linearSpeed = Math.max(0, Math.min(robot.maxLinearSpeed, desiredSpeed));

  // Update Pose
  const deltaYaw = turnRate * effectiveDt;
  robot.yaw += deltaYaw;
  const stepDist = robot.linearSpeed * effectiveDt;
  robot.x += Math.cos(robot.yaw) * stepDist;
  robot.z += Math.sin(robot.yaw) * stepDist;

  // Arena wall boundary constraints
  robot.x = Math.max(-4.5, Math.min(4.5, robot.x));
  robot.z = Math.max(-4.5, Math.min(4.5, robot.z));

  // Differential Drive Wheel Velocities
  const wheelBase = 0.22;
  const wheelRadius = 0.065;
  const vLeft = robot.linearSpeed - (turnRate * wheelBase) / 2;
  const vRight = robot.linearSpeed + (turnRate * wheelBase) / 2;
  robot.leftWheelRpm = Math.round((vLeft / wheelRadius) * (60 / (2 * Math.PI)));
  robot.rightWheelRpm = Math.round((vRight / wheelRadius) * (60 / (2 * Math.PI)));
  robot.wheelRotationAngle += (robot.linearSpeed / wheelRadius) * effectiveDt;

  // Track Metrics
  robot.distanceTravelled += stepDist;
  robot.headingChangeAccumulator += Math.abs(deltaYaw);
  robot.lastYaw = robot.yaw;

  // Battery Model (Current Draw mA from motors + idle base)
  const motorCurrentMa = (robot.linearSpeed / robot.maxLinearSpeed) * (robot.powerDrawMw / 12);
  const totalCurrentMa = 350 + motorCurrentMa;
  const hoursElapsed = effectiveDt / 3600;
  const consumedMah = totalCurrentMa * hoursElapsed;
  robot.batteryPct = Math.max(0, robot.batteryPct - (consumedMah / robot.batteryCapacityMah) * 100);

  // Store history path point every ~0.15m
  const lastHistory = robot.pathHistory[robot.pathHistory.length - 1];
  if (!lastHistory || Math.hypot(robot.x - lastHistory.x, robot.z - lastHistory.z) > 0.15) {
    robot.pathHistory.push({ x: robot.x, z: robot.z });
    if (robot.pathHistory.length > 250) robot.pathHistory.shift();
  }

  // 4. Calculate Live Dynamic Rating (0-100)
  robot.score = calculateDynamicScore(robot, elapsedSimSeconds);

  // Record score history every ~0.5 sec
  const lastScoreRecord = robot.scoreHistory[robot.scoreHistory.length - 1];
  if (!lastScoreRecord || elapsedSimSeconds - lastScoreRecord.timeSec >= 0.4) {
    robot.scoreHistory.push({ timeSec: parseFloat(elapsedSimSeconds.toFixed(1)), score: robot.score.composite });
    if (robot.scoreHistory.length > 60) robot.scoreHistory.shift();
  }
}

// ── Dynamic 5-Component Rating Calculation ─────────────────────────────────────

export function calculateDynamicScore(
  robot: RobotState,
  elapsedSimSeconds: number
): ScoreBreakdown {
  const isWarmup = elapsedSimSeconds < 1.5;

  // 1. Navigation Efficiency (25%): Direct Euclidean progress vs total distance travelled
  const distToGoal = Math.hypot(robot.goalPos.x - robot.x, robot.goalPos.z - robot.z);
  const directProgressMade = Math.max(0, robot.initialDistanceToGoal - distToGoal);
  let navScore = 100;
  if (robot.distanceTravelled > 0.3) {
    const efficiencyRatio = directProgressMade / robot.distanceTravelled;
    navScore = Math.min(100, Math.max(20, efficiencyRatio * 110));
  }

  // 2. Safety & Obstacle Avoidance (25%): Collisions penalty & near misses
  let safetyScore = 100;
  safetyScore -= robot.collisionCount * 25;       // Heavy collision penalty
  safetyScore -= (robot.nearMissCount * 0.4);     // Mild near-miss penalty
  if (robot.hasCollisionWarning) safetyScore -= 10;
  safetyScore = Math.min(100, Math.max(0, safetyScore));

  // 3. Goal Progress (20%): Proximity to final destination
  let goalScore = 0;
  if (robot.initialDistanceToGoal > 0.1) {
    const fractionCompleted = Math.max(0, 1 - distToGoal / robot.initialDistanceToGoal);
    goalScore = Math.min(100, Math.round(fractionCompleted * 100));
  }
  if (robot.isGoalReached) goalScore = 100;

  // 4. Movement Stability (15%): Low unnecessary yaw jitter / oscillation
  let stabilityScore = 100;
  if (robot.distanceTravelled > 0.5) {
    const turnPerMeter = robot.headingChangeAccumulator / robot.distanceTravelled;
    // Expected smooth turns is ~0.8-1.5 rad/m; severe zig-zags exceed 3.5 rad/m
    const instability = Math.max(0, turnPerMeter - 1.2);
    stabilityScore = Math.min(100, Math.max(25, 100 - instability * 22));
  }

  // 5. Energy Efficiency (15%): Useful distance per battery % consumed
  let energyScore = 100;
  const batteryUsed = 100 - robot.batteryPct;
  if (batteryUsed > 0.2) {
    const usefulProgress = directProgressMade;
    const progressPerPercent = usefulProgress / batteryUsed; // meters per %
    // Baseline: 1.5 - 2.5 m per 1% is good
    energyScore = Math.min(100, Math.max(30, (progressPerPercent / 1.8) * 100));
  }

  // Composite Weighted Rating:
  // Rating = 0.25 × Nav + 0.25 × Safety + 0.20 × Goal + 0.15 × Stability + 0.15 × Energy
  let composite =
    0.25 * navScore +
    0.25 * safetyScore +
    0.20 * goalScore +
    0.15 * stabilityScore +
    0.15 * energyScore;

  composite = Math.min(100, Math.max(0, Math.round(composite)));

  let statusLabel = 'Navigating Planned Waypoints';
  if (robot.isGoalReached) statusLabel = 'Goal Destination Reached';
  else if (robot.collisionCount > 0 && robot.hasCollisionWarning) statusLabel = 'Collision Detected - Evasive Reroute';
  else if (robot.sensors.front < 80) statusLabel = 'Obstacle Proximity - Dynamic Detour';
  else if (isWarmup) statusLabel = 'Sensor Calibration (Warm-Up)';

  return {
    navigation: Math.round(navScore),
    safety: Math.round(safetyScore),
    goalProgress: Math.round(goalScore),
    stability: Math.round(stabilityScore),
    energyEfficiency: Math.round(energyScore),
    composite,
    isWarmup,
    statusLabel,
  };
}
