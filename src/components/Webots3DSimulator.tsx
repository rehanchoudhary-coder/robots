'use client';

import { useEffect, useRef, useState, useCallback } from 'react';
import * as THREE from 'three';
import {
  Play,
  Pause,
  RotateCcw,
  Compass,
  Eye,
  Download,
  Info,
  CheckCircle2,
  AlertTriangle,
  Layers,
  Radio,
  Cpu,
  ExternalLink,
  Award,
  Zap,
  ShieldCheck,
  TrendingUp,
  Clock,
  Crosshair,
  BarChart3
} from 'lucide-react';
import { ComponentItem, EnvironmentItem, fetchWebotsStatus, WebotsStatus, getWebotsProjectDownloadUrl } from '@/lib/api';
import {
  RobotState,
  ScoreBreakdown,
  ObstacleObj,
  createRobotInstance,
  stepRobotPhysics,
} from '@/lib/robotSimulationEngine';


export interface SimulationTelemetryData {
  distanceM: number;
  speedKmh: number;
  obstaclesAvoided: number;
  obstaclesEncountered: number;
  batteryPercent: number;
  overallScore: number;
  scoreBreakdown: ScoreBreakdown;
  scoreHistory: Array<{ timeSec: number; score: number }>;
  robotName: string;
  collisionCount: number;
  sensorReadings: { front: number; left: number; right: number };
  robotPose: { x: number; z: number; headingDeg: number };
}

interface Webots3DSimulatorProps {
  environment?: EnvironmentItem | null;
  components?: ComponentItem[];
  onProgressUpdate?: (progress: number) => void;
  onTelemetryUpdate?: (metrics: SimulationTelemetryData) => void;
}


type CameraViewMode = 'orbit' | 'chase' | 'topdown' | 'fpv';

export default function Webots3DSimulator({
  environment,
  components = [],
  onProgressUpdate,
  onTelemetryUpdate,
}: Webots3DSimulatorProps) {
  // Simulation Controls State
  const [isRunning, setIsRunning] = useState<boolean>(true);
  const [simSpeed, setSimSpeed] = useState<number>(1);
  const [cameraMode, setCameraMode] = useState<CameraViewMode>('orbit');
  const [activeRobotId, setActiveRobotId] = useState<'all' | 'robot_1' | 'robot_2'>('all');
  const [showGuideModal, setShowGuideModal] = useState<boolean>(false);
  const [webotsStatus, setWebotsStatus] = useState<WebotsStatus | null>(null);

  // Live Simulation Timer & Robot States for UI Display
  const [elapsedTimeSec, setElapsedTimeSec] = useState<number>(0);
  const [displayRobotA, setDisplayRobotA] = useState<RobotState | null>(null);
  const [displayRobotB, setDisplayRobotB] = useState<RobotState | null>(null);

  // ---------- DUAL ROBOT START / GOAL 3D SELECTION STATE & REFS ----------
  type SelectionMode = 'none' | 'r1_start' | 'r1_goal' | 'r2_start' | 'r2_goal';
  const [selectionMode, setSelectionMode] = useState<SelectionMode>('none');
  const selectionModeRef = useRef<SelectionMode>('none');
  selectionModeRef.current = selectionMode;

  // Robot 1 (Recommended): Start (Green), Goal (Red)
  const [startPos1, setStartPos1] = useState<THREE.Vector3 | null>(null);
  const [goalPos1, setGoalPos1] = useState<THREE.Vector3 | null>(null);
  const startMarker1Ref = useRef<THREE.Group | null>(null);
  const goalMarker1Ref = useRef<THREE.Group | null>(null);

  // Robot 2 (Baseline): Start (Blue), Goal (Orange)
  const [startPos2, setStartPos2] = useState<THREE.Vector3 | null>(null);
  const [goalPos2, setGoalPos2] = useState<THREE.Vector3 | null>(null);
  const startMarker2Ref = useRef<THREE.Group | null>(null);
  const goalMarker2Ref = useRef<THREE.Group | null>(null);

  const mountRef = useRef<HTMLDivElement | null>(null);
  const sceneRef = useRef<THREE.Scene | null>(null);
  const cameraRef = useRef<THREE.PerspectiveCamera | null>(null);
  const groundRef = useRef<THREE.Mesh | null>(null);

  // Arena Obstacles (Static ground truth)
  const obstaclesRef = useRef<ObstacleObj[]>([
    { x: 1.2, z: 0.8, radius: 0.55, label: 'Crate A' },
    { x: -1.4, z: 1.5, radius: 0.45, label: 'Cylinder 1' },
    { x: 0.6, z: -1.8, radius: 0.5, label: 'Barrier' },
    { x: -2.0, z: -1.0, radius: 0.4, label: 'Cylinder 2' },
    { x: -0.2, z: 2.8, radius: 0.6, label: 'Crate B' },
    { x: 2.8, z: -1.0, radius: 0.5, label: 'Crate C' },
    { x: 2.2, z: 2.0, radius: 0.4, label: 'Cylinder 3' },
  ]);

  // Simulation Engine State Ref (Maintains 60fps mutability)
  const simEngineRef = useRef<{
    isRunning: boolean;
    simSpeed: number;
    cameraMode: CameraViewMode;
    activeRobotId: 'all' | 'robot_1' | 'robot_2';
    elapsedSec: number;
    robotA: RobotState;
    robotB: RobotState;
    isPointerDown: boolean;
    pointerStart: { x: number; y: number };
    cameraSpherical: { radius: number; theta: number; phi: number };
  }>({
    isRunning: true,
    simSpeed: 1,
    cameraMode: 'orbit',
    activeRobotId: 'all',
    elapsedSec: 0,
    robotA: null as any,
    robotB: null as any,
    isPointerDown: false,
    pointerStart: { x: 0, y: 0 },
    cameraSpherical: { radius: 11.0, theta: Math.PI / 4, phi: Math.PI / 3 },
  });

  // Sync state refs
  useEffect(() => {
    simEngineRef.current.isRunning = isRunning;
  }, [isRunning]);

  useEffect(() => {
    simEngineRef.current.simSpeed = simSpeed;
  }, [simSpeed]);

  useEffect(() => {
    simEngineRef.current.cameraMode = cameraMode;
  }, [cameraMode]);

  useEffect(() => {
    simEngineRef.current.activeRobotId = activeRobotId;
  }, [activeRobotId]);

  // Fetch Webots status from backend
  useEffect(() => {
    fetchWebotsStatus().then((status) => {
      setWebotsStatus(status);
    });
  }, []);

  // Helper to create 3D interactive waypoint marker with badge
  const createMarker = (color: number, label: string) => {
    const group = new THREE.Group();

    // Emissive target sphere
    const sphere = new THREE.Mesh(
      new THREE.SphereGeometry(0.2, 16, 16),
      new THREE.MeshStandardMaterial({
        color,
        emissive: color,
        emissiveIntensity: 0.85,
        roughness: 0.2,
      })
    );
    sphere.position.y = 0.35;
    sphere.castShadow = true;
    group.add(sphere);

    // Target vertical metallic needle/pin
    const pin = new THREE.Mesh(
      new THREE.CylinderGeometry(0.025, 0.01, 0.35, 12),
      new THREE.MeshStandardMaterial({ color: 0xffffff, metalness: 0.85, roughness: 0.15 })
    );
    pin.position.y = 0.175;
    group.add(pin);

    // Ground target ring
    const ring = new THREE.Mesh(
      new THREE.RingGeometry(0.22, 0.36, 28),
      new THREE.MeshBasicMaterial({ color, side: THREE.DoubleSide })
    );
    ring.rotation.x = -Math.PI / 2;
    ring.position.y = 0.02;
    group.add(ring);

    // Canvas badge text sprite
    try {
      const canvas = document.createElement('canvas');
      canvas.width = 160;
      canvas.height = 48;
      const ctx = canvas.getContext('2d');
      if (ctx) {
        ctx.fillStyle = 'rgba(7, 27, 50, 0.85)';
        if (typeof ctx.roundRect === 'function') {
          ctx.roundRect(2, 2, 156, 44, 8);
        } else {
          ctx.rect(2, 2, 156, 44);
        }
        ctx.fill();
        ctx.strokeStyle = `#${color.toString(16).padStart(6, '0')}`;
        ctx.lineWidth = 3;
        ctx.stroke();
        ctx.fillStyle = '#ffffff';
        ctx.font = 'bold 18px monospace';
        ctx.textAlign = 'center';
        ctx.textBaseline = 'middle';
        ctx.fillText(label, 80, 24);

        const texture = new THREE.CanvasTexture(canvas);
        const spriteMat = new THREE.SpriteMaterial({ map: texture, transparent: true });
        const sprite = new THREE.Sprite(spriteMat);
        sprite.scale.set(0.9, 0.27, 1);
        sprite.position.y = 0.65;
        group.add(sprite);
      }
    } catch (e) {
      // fallback without sprite if canvas fails
    }

    return group;
  };

  // Helper to place marker and update state
  const placeMarker = (mode: SelectionMode, point: THREE.Vector3) => {
    const scene = sceneRef.current;
    if (!scene) return;

    if (mode === 'r1_start') {
      if (startMarker1Ref.current) scene.remove(startMarker1Ref.current);
      const marker = createMarker(0x10b981, 'R1 START');
      marker.position.set(point.x, 0, point.z);
      scene.add(marker);
      startMarker1Ref.current = marker;
      setStartPos1(point.clone());
    } else if (mode === 'r1_goal') {
      if (goalMarker1Ref.current) scene.remove(goalMarker1Ref.current);
      const marker = createMarker(0xef4444, 'R1 GOAL');
      marker.position.set(point.x, 0, point.z);
      scene.add(marker);
      goalMarker1Ref.current = marker;
      setGoalPos1(point.clone());
    } else if (mode === 'r2_start') {
      if (startMarker2Ref.current) scene.remove(startMarker2Ref.current);
      const marker = createMarker(0x2563eb, 'R2 START');
      marker.position.set(point.x, 0, point.z);
      scene.add(marker);
      startMarker2Ref.current = marker;
      setStartPos2(point.clone());
    } else if (mode === 'r2_goal') {
      if (goalMarker2Ref.current) scene.remove(goalMarker2Ref.current);
      const marker = createMarker(0xf97316, 'R2 GOAL');
      marker.position.set(point.x, 0, point.z);
      scene.add(marker);
      goalMarker2Ref.current = marker;
      setGoalPos2(point.clone());
    }
  };

  // Reset Robot 1 Points
  const handleResetRobot1 = () => {
    const scene = sceneRef.current;
    if (scene) {
      if (startMarker1Ref.current) scene.remove(startMarker1Ref.current);
      if (goalMarker1Ref.current) scene.remove(goalMarker1Ref.current);

      const mStart = createMarker(0x10b981, 'R1 START');
      mStart.position.set(-3.2, 0, -3.2);
      scene.add(mStart);
      startMarker1Ref.current = mStart;

      const mGoal = createMarker(0xef4444, 'R1 GOAL');
      mGoal.position.set(3.2, 0, 3.2);
      scene.add(mGoal);
      goalMarker1Ref.current = mGoal;
    }
    setStartPos1(null);
    setGoalPos1(null);
    if (selectionMode === 'r1_start' || selectionMode === 'r1_goal') {
      setSelectionMode('none');
    }
  };

  // Reset Robot 2 Points
  const handleResetRobot2 = () => {
    const scene = sceneRef.current;
    if (scene) {
      if (startMarker2Ref.current) scene.remove(startMarker2Ref.current);
      if (goalMarker2Ref.current) scene.remove(goalMarker2Ref.current);

      const mStart = createMarker(0x2563eb, 'R2 START');
      mStart.position.set(-3.2, 0, 2.8);
      scene.add(mStart);
      startMarker2Ref.current = mStart;

      const mGoal = createMarker(0xf97316, 'R2 GOAL');
      mGoal.position.set(3.2, 0, -2.8);
      scene.add(mGoal);
      goalMarker2Ref.current = mGoal;
    }
    setStartPos2(null);
    setGoalPos2(null);
    if (selectionMode === 'r2_start' || selectionMode === 'r2_goal') {
      setSelectionMode('none');
    }
  };

  // Raycast on click when selecting start/goal
  const onCanvasClick = (e: MouseEvent) => {
    if (selectionModeRef.current === 'none') return;
    const container = mountRef.current;
    const canvas = container?.querySelector('canvas');
    if (!canvas || !cameraRef.current || !groundRef.current) return;
    const rect = canvas.getBoundingClientRect();
    const mouse = new THREE.Vector2(
      ((e.clientX - rect.left) / rect.width) * 2 - 1,
      -((e.clientY - rect.top) / rect.height) * 2 + 1
    );
    const raycaster = new THREE.Raycaster();
    raycaster.setFromCamera(mouse, cameraRef.current);
    const intersects = raycaster.intersectObject(groundRef.current);
    if (intersects.length > 0) {
      const pt = intersects[0].point;
      // validate within arena bounds (-4.5..4.5) and not inside obstacles
      const within = Math.abs(pt.x) <= 4.5 && Math.abs(pt.z) <= 4.5;
      const notInObstacle = obstaclesRef.current.every((o) => {
        const dx = pt.x - o.x;
        const dz = pt.z - o.z;
        return Math.sqrt(dx * dx + dz * dz) > o.radius + 0.35;
      });
      if (within && notInObstacle) {
        placeMarker(selectionModeRef.current, pt);
        setSelectionMode('none');
      } else {
        alert('Invalid point: Selected position is outside arena boundaries or collides with an obstacle. Please choose an open location on the ground plane.');
      }
    }
  };

  // Attach click listener once canvas is ready
  useEffect(() => {
    const container = mountRef.current;
    if (!container) return;
    const handler = (e: MouseEvent) => onCanvasClick(e);
    container.addEventListener('click', handler);
    return () => container.removeEventListener('click', handler);
  }, []);

  // Initialize robots using custom start/goal when available
  const initRobots = useCallback(() => {
    const obs = obstaclesRef.current;
    const totalWeightGrams = components.reduce((acc, c) => acc + (c.weight_g || 0), 0);
    const massKg = totalWeightGrams > 0 ? totalWeightGrams / 1000 : 1.2;

    const startA = startPos1 ? { x: startPos1.x, z: startPos1.z } : { x: -3.2, z: -3.2 };
    const goalA = goalPos1 ? { x: goalPos1.x, z: goalPos1.z } : { x: 3.2, z: 3.2 };

    const startB = startPos2 ? { x: startPos2.x, z: startPos2.z } : { x: -3.2, z: 2.8 };
    const goalB = goalPos2 ? { x: goalPos2.x, z: goalPos2.z } : { x: 3.2, z: -2.8 };

    const robotA = createRobotInstance(
      'robot_1',
      'Robot 1 (Recommended)',
      '#00f0ff',
      '#00f0ff',
      startA,
      goalA,
      obs,
      {
        massKg,
        maxSpeed: 1.25,
        sensorRangeM: components.some((c) => c.name.toLowerCase().includes('lidar')) ? 5.0 : 3.5,
      }
    );

    const robotB = createRobotInstance(
      'robot_2',
      'Robot 2 (Baseline)',
      '#f59e0b',
      '#f59e0b',
      startB,
      goalB,
      obs,
      {
        massKg: 1.5,
        maxSpeed: 0.95,
        sensorRangeM: 3.0,
      }
    );

    simEngineRef.current.robotA = robotA;
    simEngineRef.current.robotB = robotB;
    simEngineRef.current.elapsedSec = 0;
  }, [components, startPos1, goalPos1, startPos2, goalPos2]);

  // Handle Reset button
  const handleReset = useCallback(() => {
    initRobots();
    setIsRunning(true);
  }, [initRobots]);

  // Initialize robots on mount or BOM/points change
  useEffect(() => {
    initRobots();
  }, [initRobots]);

  // 3D Three.js WebGL Scene Setup & Animation Loop
  useEffect(() => {
    const container = mountRef.current;
    if (!container) return;

    const width = container.clientWidth || 800;
    const height = container.clientHeight || 480;

    // 1. Scene, Camera, Renderer
    const scene = new THREE.Scene();
    sceneRef.current = scene;
    scene.background = new THREE.Color(0x070c14);
    scene.fog = new THREE.FogExp2(0x070c14, 0.038);

    const camera = new THREE.PerspectiveCamera(50, width / height, 0.1, 100);
    cameraRef.current = camera;
    camera.position.set(6, 7.5, 7.5);

    const renderer = new THREE.WebGLRenderer({ antialias: true, alpha: true, powerPreference: 'high-performance' });
    renderer.setSize(width, height);
    renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
    renderer.shadowMap.enabled = true;
    renderer.shadowMap.type = THREE.PCFShadowMap;
    container.innerHTML = '';
    container.appendChild(renderer.domElement);

    // 2. Lighting
    const ambientLight = new THREE.AmbientLight(0xffffff, 0.75);
    scene.add(ambientLight);

    const sunLight = new THREE.DirectionalLight(0xeef5ff, 1.8);
    sunLight.position.set(8, 14, 8);
    sunLight.castShadow = true;
    sunLight.shadow.mapSize.width = 1024;
    sunLight.shadow.mapSize.height = 1024;
    sunLight.shadow.camera.near = 0.5;
    sunLight.shadow.camera.far = 30;
    sunLight.shadow.camera.left = -6;
    sunLight.shadow.camera.right = 6;
    sunLight.shadow.camera.top = 6;
    sunLight.shadow.camera.bottom = -6;
    scene.add(sunLight);

    // 3. Ground & Arena Walls
    const groundGeo = new THREE.PlaneGeometry(10, 10, 20, 20);
    const groundMat = new THREE.MeshStandardMaterial({ color: 0x0f172a, roughness: 0.65, metalness: 0.2 });
    const ground = new THREE.Mesh(groundGeo, groundMat);
    groundRef.current = ground;
    ground.rotation.x = -Math.PI / 2;
    ground.receiveShadow = true;
    scene.add(ground);

    const gridHelper = new THREE.GridHelper(10, 20, 0x00f0ff, 0x1e293b);
    gridHelper.position.y = 0.002;
    scene.add(gridHelper);

    // Boundary Walls
    const wallMat = new THREE.MeshPhysicalMaterial({
      color: 0x38bdf8,
      transmission: 0.7,
      opacity: 0.4,
      transparent: true,
      roughness: 0.1,
    });
    const createWall = (w: number, h: number, d: number, x: number, y: number, z: number) => {
      const wall = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), wallMat);
      wall.position.set(x, y, z);
      wall.castShadow = true;
      scene.add(wall);
    };
    createWall(10, 0.4, 0.1, 0, 0.2, 5);
    createWall(10, 0.4, 0.1, 0, 0.2, -5);
    createWall(0.1, 0.4, 10, 5, 0.2, 0);
    createWall(0.1, 0.4, 10, -5, 0.2, 0);

    // 4. Obstacles
    const crateMat = new THREE.MeshStandardMaterial({ color: 0xf97316, roughness: 0.5, metalness: 0.1 });
    const cylMat = new THREE.MeshStandardMaterial({ color: 0x06b6d4, roughness: 0.4, metalness: 0.2 });
    const barrierMat = new THREE.MeshStandardMaterial({ color: 0xef4444, roughness: 0.3, metalness: 0.3 });

    obstaclesRef.current.forEach((obs) => {
      if (obs.label?.includes('Cylinder')) {
        const mesh = new THREE.Mesh(new THREE.CylinderGeometry(obs.radius, obs.radius, 0.65, 24), cylMat);
        mesh.position.set(obs.x, 0.32, obs.z);
        mesh.castShadow = true;
        mesh.receiveShadow = true;
        scene.add(mesh);
      } else if (obs.label?.includes('Barrier')) {
        const mesh = new THREE.Mesh(new THREE.BoxGeometry(obs.radius * 1.5, 0.45, obs.radius * 2), barrierMat);
        mesh.position.set(obs.x, 0.22, obs.z);
        mesh.castShadow = true;
        mesh.receiveShadow = true;
        scene.add(mesh);
      } else {
        const mesh = new THREE.Mesh(new THREE.BoxGeometry(obs.radius * 1.6, 0.6, obs.radius * 1.6), crateMat);
        mesh.position.set(obs.x, 0.3, obs.z);
        mesh.castShadow = true;
        mesh.receiveShadow = true;
        scene.add(mesh);
      }
    });

    // 4b. Interactive Start/Goal Markers for Robot 1 and Robot 2
    const pStart1 = startPos1 ? startPos1 : new THREE.Vector3(-3.2, 0, -3.2);
    const mStart1 = createMarker(0x10b981, 'R1 START');
    mStart1.position.set(pStart1.x, 0, pStart1.z);
    scene.add(mStart1);
    startMarker1Ref.current = mStart1;

    const pGoal1 = goalPos1 ? goalPos1 : new THREE.Vector3(3.2, 0, 3.2);
    const mGoal1 = createMarker(0xef4444, 'R1 GOAL');
    mGoal1.position.set(pGoal1.x, 0, pGoal1.z);
    scene.add(mGoal1);
    goalMarker1Ref.current = mGoal1;

    const pStart2 = startPos2 ? startPos2 : new THREE.Vector3(-3.2, 0, 2.8);
    const mStart2 = createMarker(0x2563eb, 'R2 START');
    mStart2.position.set(pStart2.x, 0, pStart2.z);
    scene.add(mStart2);
    startMarker2Ref.current = mStart2;

    const pGoal2 = goalPos2 ? goalPos2 : new THREE.Vector3(3.2, 0, -2.8);
    const mGoal2 = createMarker(0xf97316, 'R2 GOAL');
    mGoal2.position.set(pGoal2.x, 0, pGoal2.z);
    scene.add(mGoal2);
    goalMarker2Ref.current = mGoal2;

    // 5. Robot 3D Mesh Builder
    const buildRobotMesh = (colorHex: number, accentColorHex: number) => {
      const group = new THREE.Group();

      // Chassis
      const chassis = new THREE.Mesh(
        new THREE.BoxGeometry(0.42, 0.1, 0.3),
        new THREE.MeshStandardMaterial({ color: 0x0a1424, roughness: 0.25, metalness: 0.75 })
      );
      chassis.position.y = 0.08;
      chassis.castShadow = true;
      group.add(chassis);

      // Accent Stripe
      const stripe = new THREE.Mesh(
        new THREE.BoxGeometry(0.425, 0.015, 0.305),
        new THREE.MeshBasicMaterial({ color: accentColorHex })
      );
      stripe.position.y = 0.08;
      group.add(stripe);

      // Wheels
      const wheelGeo = new THREE.CylinderGeometry(0.065, 0.065, 0.035, 24);
      const tireMat = new THREE.MeshStandardMaterial({ color: 0x1e293b, roughness: 0.8 });
      const rimMat = new THREE.MeshStandardMaterial({ color: accentColorHex, roughness: 0.3, metalness: 0.7 });

      const lWheel = new THREE.Group();
      const lTire = new THREE.Mesh(wheelGeo, tireMat);
      lTire.rotation.x = Math.PI / 2;
      lWheel.add(lTire);
      const lRim = new THREE.Mesh(new THREE.CylinderGeometry(0.04, 0.04, 0.038, 16), rimMat);
      lRim.rotation.x = Math.PI / 2;
      lWheel.add(lRim);
      lWheel.position.set(0, 0.065, 0.17);
      group.add(lWheel);

      const rWheel = new THREE.Group();
      const rTire = new THREE.Mesh(wheelGeo, tireMat);
      rTire.rotation.x = Math.PI / 2;
      rWheel.add(rTire);
      const rRim = new THREE.Mesh(new THREE.CylinderGeometry(0.04, 0.04, 0.038, 16), rimMat);
      rRim.rotation.x = Math.PI / 2;
      rWheel.add(rRim);
      rWheel.position.set(0, 0.065, -0.17);
      group.add(rWheel);

      // Casters
      const casterGeo = new THREE.SphereGeometry(0.03, 16, 16);
      const casterMat = new THREE.MeshStandardMaterial({ color: 0x94a3b8, metalness: 0.9 });
      const fCaster = new THREE.Mesh(casterGeo, casterMat);
      fCaster.position.set(0.16, 0.03, 0);
      group.add(fCaster);
      const bCaster = new THREE.Mesh(casterGeo, casterMat);
      bCaster.position.set(-0.16, 0.03, 0);
      group.add(bCaster);

      // LiDAR Dome
      const lidarPillar = new THREE.Mesh(
        new THREE.CylinderGeometry(0.035, 0.035, 0.05, 16),
        new THREE.MeshStandardMaterial({ color: 0x334155, metalness: 0.6 })
      );
      lidarPillar.position.set(0.08, 0.155, 0);
      group.add(lidarPillar);

      const lidarHead = new THREE.Mesh(
        new THREE.CylinderGeometry(0.045, 0.045, 0.04, 20),
        new THREE.MeshStandardMaterial({ color: accentColorHex, metalness: 0.7, roughness: 0.2 })
      );
      lidarHead.position.set(0.08, 0.19, 0);
      group.add(lidarHead);

      // Sensor Beam Lines
      const sensorRays = new THREE.Group();
      const rayMat = new THREE.LineBasicMaterial({ color: accentColorHex, transparent: true, opacity: 0.5 });
      const addRay = (ang: number) => {
        const pts = [new THREE.Vector3(0.2, 0.08, 0), new THREE.Vector3(0.2 + Math.cos(ang) * 1.6, 0.08, Math.sin(ang) * 1.6)];
        return new THREE.Line(new THREE.BufferGeometry().setFromPoints(pts), rayMat);
      };
      sensorRays.add(addRay(0));
      sensorRays.add(addRay(-0.45));
      sensorRays.add(addRay(0.45));
      sensorRays.add(addRay(-1.3));
      sensorRays.add(addRay(1.3));
      group.add(sensorRays);

      scene.add(group);
      return { group, lTire, rTire, lidarHead };
    };

    const meshRobotA = buildRobotMesh(0x0a1424, 0x00f0ff);
    const meshRobotB = buildRobotMesh(0x0a1424, 0xf59e0b);

    // 6. Path Trail Ribbons for Robot A and B
    const createTrail = (colorHex: number) => {
      const maxPts = 160;
      const positions = new Float32Array(maxPts * 3);
      const geo = new THREE.BufferGeometry();
      geo.setAttribute('position', new THREE.BufferAttribute(positions, 3));
      const mat = new THREE.LineBasicMaterial({ color: colorHex, linewidth: 2, transparent: true, opacity: 0.75 });
      const line = new THREE.Line(geo, mat);
      scene.add(line);
      return { line, positions, maxPts, ptr: 0 };
    };

    const trailA = createTrail(0x00f0ff);
    const trailB = createTrail(0xf59e0b);

    // 7. Interactive Orbit Pointer Drag Handlers
    const handlePointerDown = (e: PointerEvent) => {
      if (selectionModeRef.current !== 'none') return;
      simEngineRef.current.isPointerDown = true;
      simEngineRef.current.pointerStart = { x: e.clientX, y: e.clientY };
    };

    const handlePointerMove = (e: PointerEvent) => {
      const s = simEngineRef.current;
      if (!s.isPointerDown || s.cameraMode !== 'orbit') return;

      const deltaX = e.clientX - s.pointerStart.x;
      const deltaY = e.clientY - s.pointerStart.y;
      s.pointerStart = { x: e.clientX, y: e.clientY };

      s.cameraSpherical.theta -= deltaX * 0.007;
      s.cameraSpherical.phi = Math.max(0.1, Math.min(Math.PI / 2 - 0.05, s.cameraSpherical.phi - deltaY * 0.007));
    };

    const handlePointerUp = () => {
      simEngineRef.current.isPointerDown = false;
    };

    const handleWheel = (e: WheelEvent) => {
      const s = simEngineRef.current;
      if (s.cameraMode !== 'orbit') return;
      e.preventDefault();
      s.cameraSpherical.radius = Math.max(3.5, Math.min(22, s.cameraSpherical.radius + e.deltaY * 0.01));
    };

    container.addEventListener('pointerdown', handlePointerDown);
    window.addEventListener('pointermove', handlePointerMove);
    window.addEventListener('pointerup', handlePointerUp);
    container.addEventListener('wheel', handleWheel, { passive: false });

    // Handle Window / Container Resize
    const handleResize = () => {
      if (!container) return;
      const w = container.clientWidth;
      const h = container.clientHeight;
      camera.aspect = w / h;
      camera.updateProjectionMatrix();
      renderer.setSize(w, h);
    };
    window.addEventListener('resize', handleResize);

    // 8. Animation & Physics Loop (Continuous Delta-Time Physics)
    let animId: number;
    let lastTime = performance.now();
    let tickCounter = 0;

    const animate = () => {
      animId = requestAnimationFrame(animate);

      const now = performance.now();
      const dt = Math.min((now - lastTime) / 1000, 0.08); // Max clamped delta-time
      lastTime = now;

      const s = simEngineRef.current;
      if (!s.robotA || !s.robotB) return;

      // ── Physical Simulation Step ──
      if (s.isRunning) {
        s.elapsedSec += dt * s.simSpeed;

        // Step Robot A Physics
        stepRobotPhysics(s.robotA, obstaclesRef.current, s.elapsedSec, dt, s.simSpeed);

        // Step Robot B Physics (Completely independent state, goal, and kinematics)
        stepRobotPhysics(s.robotB, obstaclesRef.current, s.elapsedSec, dt, s.simSpeed);

        // Update wheel rotation & lidar rotation in 3D
        meshRobotA.lTire.rotation.z = s.robotA.wheelRotationAngle;
        meshRobotA.rTire.rotation.z = s.robotA.wheelRotationAngle;
        meshRobotA.lidarHead.rotation.y += 0.25 * s.simSpeed;

        meshRobotB.lTire.rotation.z = s.robotB.wheelRotationAngle;
        meshRobotB.rTire.rotation.z = s.robotB.wheelRotationAngle;
        meshRobotB.lidarHead.rotation.y += 0.22 * s.simSpeed;

        // Update Trail Ribbons
        if (tickCounter % 3 === 0) {
          const idxA = (trailA.ptr % trailA.maxPts) * 3;
          trailA.positions[idxA] = s.robotA.x;
          trailA.positions[idxA + 1] = 0.015;
          trailA.positions[idxA + 2] = s.robotA.z;
          trailA.line.geometry.attributes.position.needsUpdate = true;
          trailA.ptr++;

          const idxB = (trailB.ptr % trailB.maxPts) * 3;
          trailB.positions[idxB] = s.robotB.x;
          trailB.positions[idxB + 1] = 0.015;
          trailB.positions[idxB + 2] = s.robotB.z;
          trailB.line.geometry.attributes.position.needsUpdate = true;
          trailB.ptr++;
        }
      }

      // Update 3D Robot Poses
      meshRobotA.group.position.set(s.robotA.x, 0, s.robotA.z);
      meshRobotA.group.rotation.y = -s.robotA.yaw;

      meshRobotB.group.position.set(s.robotB.x, 0, s.robotB.z);
      meshRobotB.group.rotation.y = -s.robotB.yaw;

      // ── Dynamic Camera Placement ──
      const focusTarget =
        s.activeRobotId === 'robot_2'
          ? s.robotB
          : s.activeRobotId === 'robot_1'
          ? s.robotA
          : { x: (s.robotA.x + s.robotB.x) / 2, z: (s.robotA.z + s.robotB.z) / 2, yaw: s.robotA.yaw };

      if (s.cameraMode === 'orbit') {
        const { radius, theta, phi } = s.cameraSpherical;
        camera.position.set(
          focusTarget.x + radius * Math.sin(phi) * Math.cos(theta),
          radius * Math.cos(phi),
          focusTarget.z + radius * Math.sin(phi) * Math.sin(theta)
        );
        camera.lookAt(focusTarget.x, 0.25, focusTarget.z);
      } else if (s.cameraMode === 'chase') {
        const chaseDist = 2.4;
        const chaseHeight = 1.4;
        camera.position.set(
          focusTarget.x - Math.cos(focusTarget.yaw) * chaseDist,
          chaseHeight,
          focusTarget.z - Math.sin(focusTarget.yaw) * chaseDist
        );
        camera.lookAt(focusTarget.x + Math.cos(focusTarget.yaw) * 1.5, 0.2, focusTarget.z + Math.sin(focusTarget.yaw) * 1.5);
      } else if (s.cameraMode === 'topdown') {
        camera.position.set(0, 11.5, 0.01);
        camera.lookAt(0, 0, 0);
      } else if (s.cameraMode === 'fpv') {
        camera.position.set(focusTarget.x + Math.cos(focusTarget.yaw) * 0.22, 0.2, focusTarget.z + Math.sin(focusTarget.yaw) * 0.22);
        camera.lookAt(focusTarget.x + Math.cos(focusTarget.yaw) * 4.0, 0.2, focusTarget.z + Math.sin(focusTarget.yaw) * 4.0);
      }

      renderer.render(scene, camera);

      // Throttled UI Telemetry Update (8-10 Hz)
      tickCounter++;
      if (tickCounter % 6 === 0) {
        setElapsedTimeSec(s.elapsedSec);
        setDisplayRobotA({ ...s.robotA });
        setDisplayRobotB({ ...s.robotB });

        if (onProgressUpdate) {
          const progressPct = Math.min(100, Math.round((s.robotA.distanceTravelled / 14.0) * 100));
          onProgressUpdate(progressPct);
        }

        if (onTelemetryUpdate) {
          const focusRobot = s.activeRobotId === 'robot_2' ? s.robotB : s.robotA;
          onTelemetryUpdate({
            distanceM: parseFloat(focusRobot.distanceTravelled.toFixed(1)),
            speedKmh: parseFloat((focusRobot.linearSpeed * 3.6).toFixed(1)),
            obstaclesAvoided: focusRobot.avoidanceEventCount,
            obstaclesEncountered: focusRobot.avoidanceEventCount + focusRobot.collisionCount,
            batteryPercent: Math.round(focusRobot.batteryPct),
            overallScore: focusRobot.score.composite,
            scoreBreakdown: focusRobot.score,
            scoreHistory: focusRobot.scoreHistory,
            robotName: focusRobot.name,
            collisionCount: focusRobot.collisionCount,
            sensorReadings: {
              front: focusRobot.sensors.front,
              left: focusRobot.sensors.left,
              right: focusRobot.sensors.right,
            },
            robotPose: {
              x: parseFloat(focusRobot.x.toFixed(2)),
              z: parseFloat(focusRobot.z.toFixed(2)),
              headingDeg: Math.round(((-focusRobot.yaw * 180) / Math.PI + 360) % 360),
            },
          });
        }

      }
    };

    animate();

    return () => {
      cancelAnimationFrame(animId);
      window.removeEventListener('resize', handleResize);
      container.removeEventListener('pointerdown', handlePointerDown);
      window.removeEventListener('pointermove', handlePointerMove);
      window.removeEventListener('pointerup', handlePointerUp);
      container.removeEventListener('wheel', handleWheel);
      renderer.dispose();
      groundGeo.dispose();
      groundMat.dispose();
      sceneRef.current = null;
      cameraRef.current = null;
      groundRef.current = null;
    };
  }, []);

  const activeFocusRobot = activeRobotId === 'robot_2' ? displayRobotB : displayRobotA;

  return (
    <div className="relative w-full rounded-3xl overflow-hidden border border-white/80 bg-white/70 backdrop-blur-xl shadow-xl shadow-blue-900/5">
      {/* ── Top Header Bar & Dual-Robot Selector ── */}
      <div className="flex flex-wrap items-center justify-between gap-3 px-5 py-3.5 bg-white/85 backdrop-blur-md border-b border-white/80 z-10 relative">
        <div className="flex flex-wrap items-center gap-3">
          <div className="flex items-center gap-2">
            <span className="w-2.5 h-2.5 rounded-full bg-[#1169dc] animate-pulse" />
            <span className="text-xs font-mono font-bold tracking-wider text-[#071B32] uppercase">
              Webots 3D Physics Simulator
            </span>
          </div>

          {/* Real-Time Elapsed Simulation Timer */}
          <div className="flex items-center gap-1.5 px-3 py-1 rounded-full bg-white/90 border border-blue-200/60 font-mono text-xs text-[#536A82] shadow-sm">
            <Clock className="w-3.5 h-3.5 text-[#1169dc]" />
            <span>Time: </span>
            <span className="font-bold text-[#071B32]">
              {Math.floor(elapsedTimeSec / 60).toString().padStart(2, '0')}:
              {(elapsedTimeSec % 60).toFixed(1).padStart(4, '0')}s
            </span>
          </div>

          {/* Multi-Robot Filter Toggle */}
          <div className="flex items-center rounded-xl bg-blue-50/70 border border-blue-200/50 p-0.5 text-xs font-mono">
            <button
              onClick={() => setActiveRobotId('all')}
              className={`px-3 py-1 rounded-lg transition-all ${
                activeRobotId === 'all'
                  ? 'bg-[#071B32] text-white font-bold shadow-sm'
                  : 'text-[#536A82] hover:text-[#071B32]'
              }`}
            >
              Compare Both
            </button>
            <button
              onClick={() => setActiveRobotId('robot_1')}
              className={`px-2.5 py-1 rounded-lg transition-all flex items-center gap-1.5 ${
                activeRobotId === 'robot_1'
                  ? 'bg-blue-600/15 text-[#1169dc] font-bold border border-[#1169dc]/30'
                  : 'text-[#536A82] hover:text-[#071B32]'
              }`}
            >
              <span className="w-1.5 h-1.5 rounded-full bg-[#00CDEB]" />
              Robot 1 (Recommended)
            </button>
            <button
              onClick={() => setActiveRobotId('robot_2')}
              className={`px-2.5 py-1 rounded-lg transition-all flex items-center gap-1.5 ${
                activeRobotId === 'robot_2'
                  ? 'bg-amber-500/15 text-amber-800 font-bold border border-amber-500/30'
                  : 'text-[#536A82] hover:text-[#071B32]'
              }`}
            >
              <span className="w-1.5 h-1.5 rounded-full bg-amber-500" />
              Robot 2 (Baseline)
            </button>
          </div>
        </div>

        <div className="flex items-center gap-2">
          {/* Download Webots Project Button */}
          <a
            href={getWebotsProjectDownloadUrl()}
            download
            className="flex items-center gap-1.5 px-3 py-1.5 text-xs font-semibold rounded-xl bg-blue-50 text-[#1169dc] hover:bg-blue-100 border border-blue-200/80 transition-colors shadow-sm"
          >
            <Download className="w-3.5 h-3.5" />
            <span>Export Webots .WBT</span>
          </a>

          {/* Setup Guide */}
          <button
            onClick={() => setShowGuideModal(true)}
            className="flex items-center gap-1.5 px-3 py-1.5 text-xs font-semibold rounded-xl bg-white text-[#071B32] hover:bg-blue-50/70 border border-white/80 transition-colors shadow-sm"
          >
            <Info className="w-3.5 h-3.5 text-amber-600" />
            <span>Setup Guide</span>
          </button>
        </div>
      </div>

      {/* ── Independent Robot Coordinate Selection Panels (Robot 1 & Robot 2) ── */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-3 px-5 py-3 bg-white/70 backdrop-blur-md border-b border-white/70 z-10 relative">
        {/* ROBOT 1 – RECOMMENDED PANEL */}
        <div className="p-3 rounded-2xl bg-white/80 border border-emerald-500/30 shadow-sm space-y-2.5">
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-2">
              <span className="w-2.5 h-2.5 rounded-full bg-[#00f0ff]" />
              <span className="font-bold text-xs text-[#071B32] font-mono">ROBOT 1 (RECOMMENDED)</span>
            </div>
            {(startPos1 || goalPos1) && (
              <button
                onClick={handleResetRobot1}
                className="px-2 py-0.5 rounded-lg bg-emerald-50 hover:bg-emerald-100 text-emerald-800 text-[10px] font-mono font-bold border border-emerald-200 transition-colors"
              >
                Reset Robot 1
              </button>
            )}
          </div>

          {/* Buttons: Set Start & Set Goal */}
          <div className="flex flex-wrap items-center gap-2">
            <button
              onClick={() => {
                setIsRunning(false);
                setSelectionMode(selectionMode === 'r1_start' ? 'none' : 'r1_start');
              }}
              className={`flex-1 flex items-center justify-center gap-1.5 px-2.5 py-1.5 rounded-xl font-bold font-mono text-xs transition-all ${
                selectionMode === 'r1_start'
                  ? 'bg-emerald-600 text-white ring-2 ring-emerald-300 animate-pulse shadow-md'
                  : 'bg-emerald-50 text-emerald-800 hover:bg-emerald-100 border border-emerald-300'
              }`}
            >
              <span className="w-2 h-2 rounded-full bg-emerald-500" />
              {selectionMode === 'r1_start' ? 'Click Ground for R1 Start' : 'Set Start Point 1'}
            </button>

            <button
              onClick={() => {
                setIsRunning(false);
                setSelectionMode(selectionMode === 'r1_goal' ? 'none' : 'r1_goal');
              }}
              className={`flex-1 flex items-center justify-center gap-1.5 px-2.5 py-1.5 rounded-xl font-bold font-mono text-xs transition-all ${
                selectionMode === 'r1_goal'
                  ? 'bg-rose-600 text-white ring-2 ring-rose-300 animate-pulse shadow-md'
                  : 'bg-rose-50 text-rose-800 hover:bg-rose-100 border border-rose-300'
              }`}
            >
              <span className="w-2 h-2 rounded-full bg-rose-500" />
              {selectionMode === 'r1_goal' ? 'Click Ground for R1 Goal' : 'Set Goal Point 1'}
            </button>
          </div>

          {/* Coordinate Displays */}
          <div className="grid grid-cols-2 gap-2 text-[10px] font-mono">
            <div className="p-1.5 rounded-lg bg-emerald-50/70 border border-emerald-200/80">
              <span className="text-emerald-700 block text-[9px] uppercase font-bold">Start 1 (X, Y, Z)</span>
              <span className="text-emerald-950 font-bold">
                {startPos1 ? `[${startPos1.x.toFixed(2)}, 0.00, ${startPos1.z.toFixed(2)}]` : '[-3.20, 0.00, -3.20]'}
              </span>
            </div>
            <div className="p-1.5 rounded-lg bg-rose-50/70 border border-rose-200/80">
              <span className="text-rose-700 block text-[9px] uppercase font-bold">Goal 1 (X, Y, Z)</span>
              <span className="text-rose-950 font-bold">
                {goalPos1 ? `[${goalPos1.x.toFixed(2)}, 0.00, ${goalPos1.z.toFixed(2)}]` : '[3.20, 0.00, 3.20]'}
              </span>
            </div>
          </div>
        </div>

        {/* ROBOT 2 – BASELINE PANEL */}
        <div className="p-3 rounded-2xl bg-white/80 border border-blue-500/30 shadow-sm space-y-2.5">
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-2">
              <span className="w-2.5 h-2.5 rounded-full bg-[#f59e0b]" />
              <span className="font-bold text-xs text-[#071B32] font-mono">ROBOT 2 (BASELINE)</span>
            </div>
            {(startPos2 || goalPos2) && (
              <button
                onClick={handleResetRobot2}
                className="px-2 py-0.5 rounded-lg bg-blue-50 hover:bg-blue-100 text-blue-800 text-[10px] font-mono font-bold border border-blue-200 transition-colors"
              >
                Reset Robot 2
              </button>
            )}
          </div>

          {/* Buttons: Set Start & Set Goal */}
          <div className="flex flex-wrap items-center gap-2">
            <button
              onClick={() => {
                setIsRunning(false);
                setSelectionMode(selectionMode === 'r2_start' ? 'none' : 'r2_start');
              }}
              className={`flex-1 flex items-center justify-center gap-1.5 px-2.5 py-1.5 rounded-xl font-bold font-mono text-xs transition-all ${
                selectionMode === 'r2_start'
                  ? 'bg-blue-600 text-white ring-2 ring-blue-300 animate-pulse shadow-md'
                  : 'bg-blue-50 text-blue-800 hover:bg-blue-100 border border-blue-300'
              }`}
            >
              <span className="w-2 h-2 rounded-full bg-blue-500" />
              {selectionMode === 'r2_start' ? 'Click Ground for R2 Start' : 'Set Start Point 2'}
            </button>

            <button
              onClick={() => {
                setIsRunning(false);
                setSelectionMode(selectionMode === 'r2_goal' ? 'none' : 'r2_goal');
              }}
              className={`flex-1 flex items-center justify-center gap-1.5 px-2.5 py-1.5 rounded-xl font-bold font-mono text-xs transition-all ${
                selectionMode === 'r2_goal'
                  ? 'bg-orange-600 text-white ring-2 ring-orange-300 animate-pulse shadow-md'
                  : 'bg-orange-50 text-orange-800 hover:bg-orange-100 border border-orange-300'
              }`}
            >
              <span className="w-2 h-2 rounded-full bg-orange-500" />
              {selectionMode === 'r2_goal' ? 'Click Ground for R2 Goal' : 'Set Goal Point 2'}
            </button>
          </div>

          {/* Coordinate Displays */}
          <div className="grid grid-cols-2 gap-2 text-[10px] font-mono">
            <div className="p-1.5 rounded-lg bg-blue-50/70 border border-blue-200/80">
              <span className="text-blue-700 block text-[9px] uppercase font-bold">Start 2 (X, Y, Z)</span>
              <span className="text-blue-950 font-bold">
                {startPos2 ? `[${startPos2.x.toFixed(2)}, 0.00, ${startPos2.z.toFixed(2)}]` : '[-3.20, 0.00, 2.80]'}
              </span>
            </div>
            <div className="p-1.5 rounded-lg bg-orange-50/70 border border-orange-200/80">
              <span className="text-orange-700 block text-[9px] uppercase font-bold">Goal 2 (X, Y, Z)</span>
              <span className="text-orange-950 font-bold">
                {goalPos2 ? `[${goalPos2.x.toFixed(2)}, 0.00, ${goalPos2.z.toFixed(2)}]` : '[3.20, 0.00, -2.80]'}
              </span>
            </div>
          </div>
        </div>
      </div>

      {/* ── 3D Viewport Mount ── */}
      <div
        ref={mountRef}
        className="w-full h-[490px] cursor-grab active:cursor-grabbing relative select-none"
      >
        {selectionMode !== 'none' && (
          <div className="absolute top-4 left-1/2 -translate-x-1/2 z-30 bg-white/95 border border-[#1169dc]/40 backdrop-blur-md px-5 py-2.5 rounded-2xl text-center shadow-xl pointer-events-auto">
            <p className="text-xs font-mono font-bold text-[#071B32] flex items-center gap-2">
              <span className={`w-2.5 h-2.5 rounded-full animate-ping ${
                selectionMode === 'r1_start' ? 'bg-emerald-500' :
                selectionMode === 'r1_goal' ? 'bg-rose-500' :
                selectionMode === 'r2_start' ? 'bg-blue-600' : 'bg-orange-500'
              }`} />
              Click anywhere on the 3D ground plane to position{' '}
              <span className={`font-black ${
                selectionMode === 'r1_start' ? 'text-emerald-700' :
                selectionMode === 'r1_goal' ? 'text-rose-700' :
                selectionMode === 'r2_start' ? 'text-blue-700' : 'text-orange-700'
              }`}>
                {selectionMode === 'r1_start' ? 'Robot 1 START (Green)' :
                 selectionMode === 'r1_goal' ? 'Robot 1 GOAL (Red)' :
                 selectionMode === 'r2_start' ? 'Robot 2 START (Blue)' : 'Robot 2 GOAL (Orange)'}
              </span>{' '}
              marker
            </p>
            <button
              onClick={() => setSelectionMode('none')}
              className="mt-1 text-[11px] text-[#536A82] hover:text-[#071B32] underline cursor-pointer"
            >
              Cancel Selection
            </button>
          </div>
        )}
      </div>

      {/* ── View Camera Switcher (Top-Right Floating) ── */}
      <div className="absolute top-16 right-4 z-10 flex flex-col gap-1.5 bg-white/90 backdrop-blur-md p-1.5 rounded-2xl border border-white/80 shadow-lg text-[#071B32]">
        <span className="text-[10px] font-mono text-[#536A82] uppercase font-bold px-2 py-0.5">CAMERA VIEW</span>
        {(
          [
            { id: 'orbit', label: '3D Orbit', icon: RotateCcw },
            { id: 'chase', label: 'Chase Cam', icon: Eye },
            { id: 'topdown', label: 'Top-Down', icon: Layers },
            { id: 'fpv', label: 'Robot POV', icon: Compass },
          ] as const
        ).map((mode) => {
          const Icon = mode.icon;
          const isActive = cameraMode === mode.id;
          return (
            <button
              key={mode.id}
              onClick={() => setCameraMode(mode.id)}
              className={`flex items-center gap-2 px-2.5 py-1 text-xs rounded-xl font-medium transition-all ${
                isActive
                  ? 'bg-[#071B32] text-white font-bold shadow-md'
                  : 'text-[#536A82] hover:bg-blue-50/70 hover:text-[#071B32]'
              }`}
            >
              <Icon className="w-3.5 h-3.5" />
              <span>{mode.label}</span>
            </button>
          );
        })}
      </div>

      {/* ── Bottom Controls Bar ── */}
      <div className="flex flex-wrap items-center justify-between gap-4 px-5 py-3.5 bg-white/90 backdrop-blur-md border-t border-white/80 z-10 relative">
        {/* Play/Pause/Reset Controls */}
        <div className="flex items-center gap-2">
          <button
            onClick={() => setIsRunning(!isRunning)}
            className={`flex items-center gap-2 px-4 py-2 rounded-xl text-xs font-bold transition-all shadow-md ${
              isRunning
                ? 'bg-amber-500 text-white hover:bg-amber-600'
                : 'bg-emerald-600 text-white hover:bg-emerald-700'
            }`}
          >
            {isRunning ? <Pause className="w-4 h-4 fill-current" /> : <Play className="w-4 h-4 fill-current" />}
            <span>{isRunning ? 'Pause Sim' : 'Resume Sim'}</span>
          </button>

          <button
            onClick={handleReset}
            className="flex items-center gap-1.5 px-3 py-2 rounded-xl text-xs font-semibold bg-white hover:bg-blue-50 text-[#071B32] border border-white/80 shadow-sm transition-colors"
          >
            <RotateCcw className="w-3.5 h-3.5" />
            <span>Reset Simulation</span>
          </button>
        </div>

        {/* Speed Multiplier */}
        <div className="flex items-center gap-2 font-mono text-xs">
          <span className="text-[#536A82]">Simulation Speed:</span>
          {[1, 2, 4].map((spd) => (
            <button
              key={spd}
              onClick={() => setSimSpeed(spd)}
              className={`px-2.5 py-1 rounded-lg font-bold transition-colors ${
                simSpeed === spd
                  ? 'bg-[#1169dc] text-white shadow-sm'
                  : 'bg-white text-[#536A82] hover:bg-blue-50 border border-white/80'
              }`}
            >
              {spd}x
            </button>
          ))}
        </div>

        {/* Navigation & Marker Legend */}
        <div className="flex flex-wrap items-center gap-3 font-mono text-[11px]">
          <div className="flex items-center gap-1.5">
            <span className="w-2.5 h-2.5 rounded-full bg-emerald-500 shadow-sm" />
            <span className="text-[#071B32] font-semibold">R1 Start</span>
          </div>
          <div className="flex items-center gap-1.5">
            <span className="w-2.5 h-2.5 rounded-full bg-rose-500 shadow-sm" />
            <span className="text-[#071B32] font-semibold">R1 Goal</span>
          </div>
          <div className="flex items-center gap-1.5">
            <span className="w-2.5 h-2.5 rounded-full bg-blue-600 shadow-sm" />
            <span className="text-[#071B32] font-semibold">R2 Start</span>
          </div>
          <div className="flex items-center gap-1.5">
            <span className="w-2.5 h-2.5 rounded-full bg-orange-500 shadow-sm" />
            <span className="text-[#071B32] font-semibold">R2 Goal</span>
          </div>
        </div>
      </div>

      {/* ── Webots Setup & Native Execution Guide Modal ── */}
      {showGuideModal && (
        <div className="fixed inset-0 bg-[#071B32]/50 backdrop-blur-md z-50 flex items-center justify-center p-4">
          <div className="bg-white/95 border border-white/80 rounded-3xl max-w-2xl w-full p-6 text-[#071B32] space-y-6 shadow-2xl max-h-[90vh] overflow-y-auto">
            <div className="flex items-center justify-between border-b border-blue-100 pb-4">
              <div className="flex items-center gap-3">
                <div className="p-2.5 rounded-2xl bg-blue-50 text-[#1169dc] border border-blue-200">
                  <Cpu className="w-6 h-6" />
                </div>
                <div>
                  <h3 className="text-xl font-bold text-[#071B32]">Robosim Webots 3D Simulator Integration</h3>
                  <p className="text-xs text-[#536A82]">Independent A* Pathing & Real-Time Kinematics</p>
                </div>
              </div>
              <button
                onClick={() => setShowGuideModal(false)}
                className="text-gray-400 hover:text-[#071B32] text-xl p-1 font-bold cursor-pointer"
              >
                ✕
              </button>
            </div>

            <div className="space-y-4 text-sm leading-relaxed">
              <div className="p-4 rounded-2xl bg-blue-50/60 border border-blue-200/60 space-y-2">
                <div className="font-bold text-[#1169dc] flex items-center gap-2">
                  <CheckCircle2 className="w-4 h-4 text-emerald-600" />
                  Independent Multi-Robot Navigation
                </div>
                <p className="text-[#536A82] text-xs">
                  Every robot calculates its own navigation path using <strong>A* waypoint planning</strong> and reactive obstacle avoidance. Robot trajectories, sensor hitpoints, battery drain, and scores are isolated and calculated per robot ID.
                </p>
              </div>

              <div className="p-4 rounded-2xl bg-emerald-50/60 border border-emerald-200/60 space-y-2">
                <div className="font-bold text-emerald-800 flex items-center gap-2">
                  <Award className="w-4 h-4 text-emerald-600" />
                  Live Dynamic Performance Rating
                </div>
                <p className="text-[#536A82] text-xs">
                  Rating is computed in real time from measurable telemetry:
                  <br />
                  <code className="text-[#071B32] font-mono text-[11px] block mt-1 font-semibold">
                    Rating = 0.25 × Navigation + 0.25 × Safety + 0.20 × Goal + 0.15 × Stability + 0.15 × Energy
                  </code>
                </p>
              </div>

              <div className="space-y-2">
                <h4 className="font-bold text-[#071B32] text-sm">How to Run in Native Webots Desktop:</h4>
                <ol className="list-decimal list-inside space-y-1.5 text-xs text-[#536A82]">
                  <li>Download and install Webots (free, open-source) from Cyberbotics.</li>
                  <li>Click <strong>&quot;Export Webots .WBT&quot;</strong> to download the configured project archive.</li>
                  <li>Extract the archive into your preferred folder.</li>
                  <li>Open Webots, select <strong>File → Open World...</strong>, and choose <code className="text-[#1169dc] font-mono">budget_robot_arena.wbt</code>.</li>
                  <li>Click Play to run the simulation with native ODE dynamics.</li>
                </ol>
              </div>
            </div>

            <div className="flex items-center justify-between pt-4 border-t border-blue-100">
              <a
                href="https://cyberbotics.com/#download"
                target="_blank"
                rel="noreferrer"
                className="flex items-center gap-2 text-xs text-[#1169dc] font-bold hover:underline"
              >
                <span>Download Webots R2023b</span>
                <ExternalLink className="w-3.5 h-3.5" />
              </a>
              <button
                onClick={() => setShowGuideModal(false)}
                className="px-5 py-2 rounded-xl text-xs font-bold bg-[#071B32] text-white hover:bg-[#1169dc] transition-colors"
              >
                Close Guide
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
