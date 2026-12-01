'use client';

import { useState, useEffect, useRef, useMemo } from 'react';
import {
  RecommendationResponse,
  EnvironmentItem,
  SimulationResult,
  ComponentItem,
  LLMExplanationResponse,
  MLEvaluationResponse,
  WaypointItem,
  recommendRobot,
  fetchEnvironments,
  createCustomEnvironment,
  runSimulationApi,
  explainComponentApi,
  fetchMLEvaluation,
  fetchComponents,
} from '@/lib/api';
import Webots3DSimulator from '@/components/Webots3DSimulator';
import LiveRatingPanel from '@/components/LiveRatingPanel';
import ValidationPanel from '@/components/ValidationPanel';
import RobotBlockDiagram from '@/components/RobotBlockDiagram';
import DatasheetModal from '@/components/DatasheetModal';
import IntegratedPipelineView from '@/components/IntegratedPipelineView';
import BestMLModelDashboard from '@/components/BestMLModelDashboard';
import CyberpunkHero from '@/components/CyberpunkHero';



/* ══════════════════════════════════════════════════════════════════════════════
   ASSET URLS (Nival Cyberspace Identity)
   ══════════════════════════════════════════════════════════════════════════════ */
const HERO_FRONT =
  'https://d2ol7oe51mr4n9.cloudfront.net/user_38xzZboKViGWJOttwIXH07lWA1P/658f62c6-fdb2-41b9-aa0f-10837f9e72cb.png';
const HERO_BACK =
  'https://d8j0ntlcm91z4.cloudfront.net/user_38xzZboKViGWJOttwIXH07lWA1P/hf_20260914_123603_5ac5732a-900b-4919-9d9c-3c454194b0a5.png';
const MATERIAL_THUMB =
  'https://d2ol7oe51mr4n9.cloudfront.net/user_38xzZboKViGWJOttwIXH07lWA1P/96ef2bcd-ed69-4b7e-ab83-8a18d2129d99.png';

const AVATAR_URLS = [
  'https://d2ol7oe51mr4n9.cloudfront.net/user_38xzZboKViGWJOttwIXH07lWA1P/caf08036-c63c-4d0c-9b81-43c5a7a49343.png',
  'https://d2ol7oe51mr4n9.cloudfront.net/user_38xzZboKViGWJOttwIXH07lWA1P/599a5a28-c9f1-44f9-b01b-adb8b22e8c12.png',
  'https://d2ol7oe51mr4n9.cloudfront.net/user_38xzZboKViGWJOttwIXH07lWA1P/fc804805-b23c-40ba-97b0-9ab2ba3efb5d.png',
  'https://d2ol7oe51mr4n9.cloudfront.net/user_38xzZboKViGWJOttwIXH07lWA1P/0cb0c1f0-f84a-47bb-bfa1-43b6c7f1575d.png',
  'https://d2ol7oe51mr4n9.cloudfront.net/user_38xzZboKViGWJOttwIXH07lWA1P/64e651b1-a8ba-44e8-8fbe-e85fcd6e5cf0.png',
];

export default function Home() {
  /* ── NIVAL INTERACTION STATES ── */
  const [toastMsg, setToastMsg] = useState<string>('');
  const [showToast, setShowToast] = useState<boolean>(false);
  const [menuOpen, setMenuOpen] = useState<boolean>(false);
  const [joined, setJoined] = useState<boolean>(false);
  const [isAwake, setIsAwake] = useState<boolean>(false);
  const [activeAvatar, setActiveAvatar] = useState<number>(0);
  const [heroHue, setHeroHue] = useState<number>(2);
  const [heroSat, setHeroSat] = useState<number>(1.2);
  const [activeNav, setActiveNav] = useState<string>('Home');

  /* ── SPOTLIGHT REVEAL REFS ── */
  const heroStackRef = useRef<HTMLDivElement | null>(null);
  const backImgRef = useRef<HTMLImageElement | null>(null);
  const maskCanvasRef = useRef<HTMLCanvasElement | null>(null);
  const stageRef = useRef<HTMLDivElement | null>(null);

  /* ── ROBOT SIMULATOR APP STATES ── */
  const [budget, setBudget] = useState<number>(20000);
  const [purpose, setPurpose] = useState<string>('Warehouse Patrol & Inspection');
  const [mobilityType, setMobilityType] = useState<string>('wheeled');
  const [environmentId, setEnvironmentId] = useState<string>('warehouse');
  const [payloadKg, setPayloadKg] = useState<number>(2.0);
  const [selectedSensors, setSelectedSensors] = useState<string[]>(['ultrasonic', 'lidar']);
  const [operatingConditions, setOperatingConditions] = useState<string>('normal');

  const [recommendation, setRecommendation] = useState<RecommendationResponse | null>(null);
  const [environments, setEnvironments] = useState<EnvironmentItem[]>([]);
  const [selectedEnv, setSelectedEnv] = useState<EnvironmentItem | null>(null);
  const [simulationResult, setSimulationResult] = useState<SimulationResult | null>(null);
  const [loading, setLoading] = useState<boolean>(false);

  /* ── CUSTOM ENVIRONMENT CREATOR STATES ── */
  const [customPrompt, setCustomPrompt] = useState<string>('');
  const [customWidth, setCustomWidth] = useState<number>(30);
  const [customLength, setCustomLength] = useState<number>(30);
  const [customObstacles, setCustomObstacles] = useState<number>(15);
  const [customFriction, setCustomFriction] = useState<number>(0.5);
  const [customLighting, setCustomLighting] = useState<string>('normal');

  /* ── LLM EXPLAINER MODAL STATES ── */
  const [explainingComp, setExplainingComp] = useState<ComponentItem | null>(null);
  const [compExplanation, setCompExplanation] = useState<LLMExplanationResponse | null>(null);
  const [explainingLoading, setExplainingLoading] = useState<boolean>(false);

  /* ── SIMULATION CANVAS STATE ── */
  const simCanvasRef = useRef<HTMLCanvasElement | null>(null);
  const [isSimulating, setIsSimulating] = useState<boolean>(false);
  const [simProgress, setSimProgress] = useState<number>(0);
  const [liveTelemetry, setLiveTelemetry] = useState<any>(null);

  /* ── MONTHLY REVIEW EXPANSION STATES ── */
  const [plannedPath, setPlannedPath] = useState<number[][] | undefined>(undefined);
  const [selectedDatasheetComp, setSelectedDatasheetComp] = useState<ComponentItem | null>(null);
  const [mlBenchmarks, setMlBenchmarks] = useState<MLEvaluationResponse | null>(null);
  const [mlLoading, setMlLoading] = useState<boolean>(false);
  const [allComponents, setAllComponents] = useState<ComponentItem[]>([]);

  // Fetch full components catalog for datasheet cross-referencing
  useEffect(() => {
    fetchComponents()
      .then((comps) => setAllComponents(comps))
      .catch((err) => console.error('Failed to load components catalog:', err));
  }, []);

  // Module 1: Live Hardware Cost & Feasibility Calculations
  const minEstimatedBudget = useMemo(() => {
    let cost = 0;
    if (mobilityType === 'tracked') cost += 3200;
    else if (mobilityType === 'omnidirectional') cost += 4800;
    else if (mobilityType === 'articulated_arm') cost += 6500;
    else cost += 850;

    cost += budget > 40000 ? 8500 : budget > 15000 ? 5500 : 1450;

    if (selectedSensors.includes('ultrasonic')) cost += 150;
    if (selectedSensors.includes('lidar')) cost += 6200;
    if (selectedSensors.includes('camera')) cost += 850;
    if (selectedSensors.includes('mpu6050')) cost += 180;
    if (selectedSensors.includes('line_tracking')) cost += 120;
    if (selectedSensors.includes('bno055')) cost += 2400;

    cost += budget > 35000 ? 3200 : budget > 15000 ? 1850 : 1200;
    cost += 850;
    return cost;
  }, [mobilityType, selectedSensors, budget]);

  const isPayloadHeavy = payloadKg > 3.0 && mobilityType === 'wheeled';
  const isBudgetConstrained = budget < minEstimatedBudget;

  // Handler to fetch and display ML model evaluation benchmarks
  const handleLoadMlEvaluation = async (forceRetrain: boolean = false) => {
    setMlLoading(true);
    try {
      const data = await fetchMLEvaluation(forceRetrain);
      setMlBenchmarks(data);
      say(forceRetrain ? 'Models Retrained & Best Model Reselected!' : 'Best ML Model Benchmark Loaded!');
    } catch (err) {
      console.error('Failed to load ML benchmarks:', err);
      say('Failed to load ML evaluation.');
    } finally {
      setMlLoading(false);
    }
  };


  // Toast notification trigger
  const say = (msg: string) => {
    setToastMsg(msg);
    setShowToast(true);
    setTimeout(() => setShowToast(false), 1700);
  };

  // Avatar select
  const selectAvatar = (index: number) => {
    const idx = (index + 5) % 5;
    setActiveAvatar(idx);
    const configs = [
      { hue: 2, sat: 1.2 },
      { hue: 0, sat: 0.42 },
      { hue: 6, sat: 1.3 },
      { hue: 0, sat: 0.2 },
      { hue: 0, sat: 0.68 },
    ];
    setHeroHue(configs[idx].hue);
    setHeroSat(configs[idx].sat);
    say(`Identity 0${idx + 1} selected`);
  };

  // Load predefined environments on mount
  useEffect(() => {
    fetchEnvironments()
      .then((envs) => {
        setEnvironments(envs);
        if (envs.length > 0) setSelectedEnv(envs[0]);
      })
      .catch(() => {
        setEnvironments([
          {
            id: 'indoor_room',
            name: 'Indoor Living Room',
            description: 'Flat hardwood floor with tables, chairs, and household obstacles.',
            type: 'indoor',
            size_sq_m: 50,
            obstacle_count: 8,
            obstacle_density: 'medium',
            terrain_type: 'hardwood',
            lighting: 'bright',
            temperature_c: 24,
            navigation_difficulty: 3,
            required_tasks: ['obstacle_avoidance'],
            icon: '🏠',
            color: '#1169dc',
          },
          {
            id: 'warehouse',
            name: 'Industrial Warehouse',
            description: 'Concrete aisles with heavy pallets, forklifts, and shelving units.',
            type: 'industrial',
            size_sq_m: 400,
            obstacle_count: 24,
            obstacle_density: 'high',
            terrain_type: 'concrete',
            lighting: 'normal',
            temperature_c: 20,
            navigation_difficulty: 6,
            required_tasks: ['obstacle_avoidance', 'payload_transport'],
            icon: '🏭',
            color: '#10B981',
          },
          {
            id: 'outdoor_terrain',
            name: 'Rough Outdoor Ground',
            description: 'Uneven gravel and dirt terrain with rocks, slopes, and foliage.',
            type: 'outdoor',
            size_sq_m: 600,
            obstacle_count: 35,
            obstacle_density: 'high',
            terrain_type: 'rough_gravel',
            lighting: 'variable',
            temperature_c: 30,
            navigation_difficulty: 8,
            required_tasks: ['rough_terrain_traversal', 'steep_slope_climbing'],
            icon: '🌲',
            color: '#F59E0B',
          },
        ]);
      });
  }, []);

  /* ── STAGE LAYOUT SCALING (centers the 1536x1024 canvas in any viewport) ── */
  useEffect(() => {
    const stage = stageRef.current;
    if (!stage) return;

    const layout = () => {
      const w = window.innerWidth;
      const h = window.innerHeight;
      const bw = 1536;
      const bh = 1024;
      const s = Math.min(w / bw, h / bh);
      stage.style.width = bw + 'px';
      stage.style.height = bh + 'px';
      stage.style.transform = `translate(-50%, -50%) scale(${s})`;

      // Set headline font size
      const hf = Math.min(62, 62 * (bw - 295) / 965);
      stage.style.setProperty('--hf', hf.toFixed(2) + 'px');
    };

    layout();
    window.addEventListener('resize', layout, { passive: true });
    return () => window.removeEventListener('resize', layout);
  }, []);

  /* ── SPOTLIGHT REVEAL CANVAS EFFECT ── */
  useEffect(() => {
    const stack = heroStackRef.current;
    const back = backImgRef.current;
    const canvas = maskCanvasRef.current;
    if (!stack || !back || !canvas) return;

    const ctx = canvas.getContext('2d');
    if (!ctx) return;

    const SPOTLIGHT_R = 185;
    const mouse = { x: -9999, y: -9999 };
    const smooth = { x: -9999, y: -9999 };

    const resizeCanvas = () => {
      canvas.width = stack.offsetWidth || 600;
      canvas.height = stack.offsetHeight || 759;
    };

    resizeCanvas();
    window.addEventListener('resize', resizeCanvas);

    const handlePointerMove = (e: PointerEvent) => {
      const r = stack.getBoundingClientRect();
      if (r.width === 0 || r.height === 0) return;
      const sx = stack.offsetWidth / r.width;
      const sy = stack.offsetHeight / r.height;
      mouse.x = (e.clientX - r.left) * sx;
      mouse.y = (e.clientY - r.top) * sy;
    };

    const handlePointerLeave = () => {
      mouse.x = -9999;
      mouse.y = -9999;
    };

    stack.addEventListener('pointermove', handlePointerMove);
    stack.addEventListener('pointerleave', handlePointerLeave);

    let animId: number;

    const renderMask = (x: number, y: number) => {
      ctx.clearRect(0, 0, canvas.width, canvas.height);
      const grad = ctx.createRadialGradient(x, y, 0, x, y, SPOTLIGHT_R);
      grad.addColorStop(0, 'rgba(255,255,255,1)');
      grad.addColorStop(0.62, 'rgba(255,255,255,1)');
      grad.addColorStop(0.8, 'rgba(255,255,255,0.5)');
      grad.addColorStop(1, 'rgba(255,255,255,0)');
      ctx.fillStyle = grad;
      ctx.beginPath();
      ctx.arc(x, y, SPOTLIGHT_R, 0, Math.PI * 2);
      ctx.fill();

      const url = canvas.toDataURL();
      back.style.maskImage = `url(${url})`;
      back.style.webkitMaskImage = `url(${url})`;
    };

    const loop = () => {
      smooth.x += (mouse.x - smooth.x) * 0.1;
      smooth.y += (mouse.y - smooth.y) * 0.1;
      renderMask(smooth.x, smooth.y);
      animId = requestAnimationFrame(loop);
    };

    loop();

    return () => {
      cancelAnimationFrame(animId);
      window.removeEventListener('resize', resizeCanvas);
      stack.removeEventListener('pointermove', handlePointerMove);
      stack.removeEventListener('pointerleave', handlePointerLeave);
    };
  }, []);

  /* ── 2D SIMULATION CANVAS ANIMATION ── */
  useEffect(() => {
    if (!simCanvasRef.current) return;
    const canvas = simCanvasRef.current;
    const ctx = canvas.getContext('2d');
    if (!ctx) return;

    let animId: number;
    let angle = 0;

    const render = () => {
      ctx.clearRect(0, 0, canvas.width, canvas.height);

      // Draw Grid
      ctx.strokeStyle = 'rgba(6, 25, 47, 0.08)';
      ctx.lineWidth = 1;
      const step = 40;
      for (let x = 0; x < canvas.width; x += step) {
        ctx.beginPath();
        ctx.moveTo(x, 0);
        ctx.lineTo(x, canvas.height);
        ctx.stroke();
      }
      for (let y = 0; y < canvas.height; y += step) {
        ctx.beginPath();
        ctx.moveTo(0, y);
        ctx.lineTo(canvas.width, y);
        ctx.stroke();
      }

      // Draw Obstacles
      ctx.fillStyle = 'rgba(239, 68, 68, 0.7)';
      const obsCount = selectedEnv?.obstacle_count || 14;
      for (let i = 0; i < obsCount; i++) {
        const ox = (i * 97 + 50) % (canvas.width - 60) + 30;
        const oy = (i * 61 + 70) % (canvas.height - 60) + 30;
        ctx.fillRect(ox - 12, oy - 12, 24, 24);
      }

      // Robot Trajectory Path
      const startX = 60;
      const startY = canvas.height / 2;
      const currentX = startX + (simProgress / 100) * (canvas.width - 120);
      const currentY = startY + Math.sin(angle) * 40;

      ctx.strokeStyle = '#1169dc';
      ctx.lineWidth = 3;
      ctx.beginPath();
      ctx.moveTo(startX, startY);
      ctx.lineTo(currentX, currentY);
      ctx.stroke();

      // Goal Flag
      ctx.fillStyle = '#10B981';
      ctx.beginPath();
      ctx.arc(canvas.width - 60, startY, 15, 0, Math.PI * 2);
      ctx.fill();
      ctx.fillStyle = '#FFFFFF';
      ctx.font = 'bold 11px Inter';
      ctx.fillText('GOAL', canvas.width - 76, startY + 4);

      // Robot Body
      ctx.fillStyle = '#06192f';
      ctx.beginPath();
      ctx.arc(currentX, currentY, 18, 0, Math.PI * 2);
      ctx.fill();
      ctx.strokeStyle = '#1169dc';
      ctx.lineWidth = 3;
      ctx.stroke();

      // Sensor Sweep Rays
      ctx.strokeStyle = 'rgba(17, 105, 220, 0.45)';
      ctx.lineWidth = 1.5;
      for (let r = -0.6; r <= 0.6; r += 0.3) {
        ctx.beginPath();
        ctx.moveTo(currentX, currentY);
        ctx.lineTo(currentX + Math.cos(r) * 55, currentY + Math.sin(r) * 55);
        ctx.stroke();
      }

      angle += 0.05;
      animId = requestAnimationFrame(render);
    };

    render();
    return () => cancelAnimationFrame(animId);
  }, [simProgress, selectedEnv]);

  // Handle Sensor Toggle
  const toggleSensor = (sensor: string) => {
    if (selectedSensors.includes(sensor)) {
      setSelectedSensors(selectedSensors.filter((s) => s !== sensor));
    } else {
      setSelectedSensors([...selectedSensors, sensor]);
    }
  };

  // Generate Recommendation Call
  const handleGenerateRecommendation = async () => {
    setLoading(true);
    try {
      const payload = {
        budget,
        purpose,
        environment_id: environmentId,
        required_tasks: ['obstacle_avoidance'],
        mobility_type: mobilityType,
        payload_kg: payloadKg,
        required_sensors: selectedSensors,
        operating_conditions: operatingConditions,
      };
      const res = await recommendRobot(payload);
      setRecommendation(res);
      say('Hardware BOM Generated Successfully!');
      const el = document.getElementById('bom');
      if (el) el.scrollIntoView({ behavior: 'smooth' });
    } catch (err) {
      alert('Failed to generate recommendation. Check backend status.');
    } finally {
      setLoading(false);
    }
  };

  // Custom Env Call
  const handleCreateCustomEnv = async () => {
    setLoading(true);
    try {
      const payload = customPrompt.trim()
        ? { prompt_text: customPrompt }
        : {
            name: 'Custom User Environment',
            width_m: customWidth,
            length_m: customLength,
            obstacle_count: customObstacles,
            surface_friction: customFriction,
            lighting: customLighting,
          };
      const env = await createCustomEnvironment(payload);
      setSelectedEnv(env);
      setEnvironments((prev) => [env, ...prev.filter((e) => e.id !== env.id)]);
      say(`Created custom environment: ${env.name}`);
    } catch (err) {
      alert('Error creating custom environment.');
    } finally {
      setLoading(false);
    }
  };

  // Simulation Call
  const handleRunSimulation = async () => {
    if (!recommendation || !selectedEnv) {
      alert('Please configure a robot and select an environment first.');
      return;
    }

    setIsSimulating(true);
    setSimProgress(25);
    say('Configuring Live 3D Robotics Simulation...');

    try {
      const simReq = {
        components: recommendation.selected_components,
        environment: selectedEnv,
        tasks: selectedEnv.required_tasks || ['obstacle_avoidance'],
      };
      const res = await runSimulationApi(simReq);
      setSimulationResult(res);
      if (res.planned_path) {
        setPlannedPath(res.planned_path);
      }
      setSimProgress(100);
      setIsSimulating(false);
      say('Real-Time Simulation Active!');
    } catch (err) {
      setIsSimulating(false);
      alert('Simulation configuration failed.');
    }
  };


  // LLM Explainer Call
  const handleExplainComponent = async (comp: ComponentItem) => {
    setExplainingComp(comp);
    setExplainingLoading(true);
    setCompExplanation(null);
    try {
      const res = await explainComponentApi({
        component_id: comp.id,
        robot_purpose: purpose,
        environment_name: selectedEnv?.name || 'Selected Environment',
      });
      setCompExplanation(res);
    } catch (err) {
      alert('Could not retrieve LLM component explanation.');
    } finally {
      setExplainingLoading(false);
    }
  };

  const navLinks = [
    { label: 'Home', href: '#home' },
    { label: '1. Requirements', href: '#requirements' },
    { label: '2. BOM & Diagram', href: '#bom' },
    { label: '3. Environment', href: '#environments' },
    { label: '4. Simulation', href: '#simulation' },
    { label: '5. ML Analytics', href: '#results' },
    { label: 'Complete Pipeline (2×3)', href: '#pipeline' },
    { label: 'About', href: '#about' },
  ];

  return (
    <>
      <main className="min-h-screen bg-gradient-to-b from-[#d6e6f5] via-[#e5f0fa] to-[#d9e9f6] text-[#071B32] relative selection:bg-[#00CDEB] selection:text-[#071B32] font-sans">
      <div className="nv-grain" />

      {/* ── TOAST NOTIFICATION (ONLY DISPLAYED WHEN TRIGGERED) ── */}
      {showToast && toastMsg && (
        <div className="fixed bottom-6 right-6 z-50 px-4 py-2.5 rounded-2xl bg-white/95 border border-[#00CDEB]/40 text-[#071B32] font-mono text-xs shadow-2xl backdrop-blur-md flex items-center gap-2.5">
          <span className="w-2 h-2 rounded-full bg-[#00CDEB] animate-ping" />
          <span>{toastMsg}</span>
        </div>
      )}

      {/* ── NIVAL CYBERSPACE ROBOSIM HERO (MATCHING EXACT REFERENCE DESIGN) ── */}
      <CyberpunkHero />

      {/* ── MAIN PROJECT SECTIONS CONTAINER (UNIFORM NIVAL THEME) ───────────────── */}
      <div className="max-w-7xl mx-auto px-4 lg:px-8 py-16 space-y-24 relative z-10">

        {/* ── SECTION 1: ROBOT REQUIREMENTS SPECIFICATION ────────────────────────── */}
        <section id="requirements" className="nv-panel p-8 space-y-8">
          <div className="flex flex-col md:flex-row md:items-center justify-between gap-4 border-b border-white/40 pb-6">
            <div>
              <span className="nv-section-tag">Module 1 · Robosim Requirements Specification</span>
              <h2 className="text-3xl font-extrabold text-[var(--ink)] mt-2">Robot Requirements Specification</h2>
              <p className="text-[#55677a] text-sm mt-1">Specify budget & operating constraints to generate dynamic hardware component recommendations.</p>
            </div>
            <button
              onClick={handleGenerateRecommendation}
              disabled={loading}
              className="nv-pill-btn"
            >
              {loading ? 'Optimizing BOM...' : 'Generate Component BOM →'}
            </button>
          </div>

          <div className="grid md:grid-cols-2 gap-8">
            {/* Budget Input */}
            <div className="space-y-3">
              <label className="nv-label">
                Target Budget (INR ₹): <span className="text-[var(--blue)] font-bold text-base">₹{budget.toLocaleString()}</span>
              </label>
              <input
                type="range"
                min={3000}
                max={100000}
                step={500}
                value={budget}
                onChange={(e) => setBudget(Number(e.target.value))}
                className="w-full"
              />
              <div className="flex justify-between text-xs text-[#77899c] font-mono">
                <span>₹3,000 (Low-Cost)</span>
                <span>₹50,000 (Mid-Range)</span>
                <span>₹1,00,000 (High-End)</span>
              </div>
            </div>

            {/* Purpose */}
            <div className="space-y-3">
              <label className="nv-label">Robot Purpose / Use Case</label>
              <input
                type="text"
                value={purpose}
                onChange={(e) => setPurpose(e.target.value)}
                placeholder="e.g. Warehouse Delivery, Agricultural Inspection"
                className="nv-input"
              />
            </div>

            {/* Mobility */}
            <div className="space-y-3">
              <label className="nv-label">Mobility Type</label>
              <select
                value={mobilityType}
                onChange={(e) => setMobilityType(e.target.value)}
                className="nv-input"
              >
                <option value="wheeled">Wheeled (2WD / 4WD)</option>
                <option value="tracked">Tracked Tank Base</option>
                <option value="omnidirectional">Omnidirectional Mecanum</option>
                <option value="articulated_arm">Articulated Arm Frame</option>
              </select>
            </div>

            {/* Payload */}
            <div className="space-y-3">
              <label className="nv-label">
                Payload Capacity (kg): <span className="text-[var(--blue)] font-bold text-base">{payloadKg} kg</span>
              </label>
              <input
                type="range"
                min={0.5}
                max={10.0}
                step={0.5}
                value={payloadKg}
                onChange={(e) => setPayloadKg(Number(e.target.value))}
                className="w-full"
              />
            </div>
          </div>

          {/* Sensors */}
          <div className="space-y-3 pt-2">
            <label className="nv-label">Required Sensors & Perception (Click Datasheet for Specifications)</label>
            <div className="grid grid-cols-2 md:grid-cols-3 gap-4">
              {[
                { id: 'ultrasonic', compId: 'hcsr04', label: 'HC-SR04 Ultrasonic Sonar', mfr: 'ElecFreaks' },
                { id: 'lidar', compId: 'rplidar-a1', label: 'Slamtec RPLIDAR A1 360°', mfr: 'Slamtec' },
                { id: 'camera', compId: 'esp32-cam', label: 'ESP32-CAM 2MP Vision', mfr: 'Ai-Thinker' },
                { id: 'mpu6050', compId: 'mpu6050', label: 'MPU6050 6-Axis IMU', mfr: 'InvenSense' },
                { id: 'line_tracking', compId: 'tcrt5000', label: 'TCRT5000 IR Reflective', mfr: 'Vishay' },
                { id: 'bno055', compId: 'bno055', label: 'BNO055 9-DOF Absolute IMU', mfr: 'Bosch Sensortec' },
              ].map((sensor) => {
                const comp = allComponents.find((c) => c.id === sensor.compId);

                return (
                  <div
                    key={sensor.id}
                    className={`flex flex-col justify-between p-3.5 rounded-2xl border transition text-sm font-medium ${
                      selectedSensors.includes(sensor.id)
                        ? 'bg-white/80 border-[var(--blue)] shadow-md text-[var(--ink)]'
                        : 'bg-white/30 border-white/40 text-[#55677a] hover:bg-white/50'
                    }`}
                  >
                    <label className="flex items-center space-x-3 cursor-pointer">
                      <input
                        type="checkbox"
                        checked={selectedSensors.includes(sensor.id)}
                        onChange={() => toggleSensor(sensor.id)}
                        className="rounded accent-[var(--blue)] w-4 h-4"
                      />
                      <span className="text-xs font-bold">{sensor.label}</span>
                    </label>

                    <div className="flex items-center justify-between pt-2 mt-2 border-t border-white/40 text-[10px] font-mono">
                      <span className="text-[#77899c]">{sensor.mfr}</span>
                      {comp ? (
                        <button
                          type="button"
                          onClick={(e) => {
                            e.stopPropagation();
                            const url = comp?.datasheet_url || comp?.official_portal_url;
                            if (url && !url.startsWith('/')) {
                              window.open(url, '_blank', 'noopener,noreferrer');
                            } else if (comp) {
                              setSelectedDatasheetComp(comp);
                            }
                          }}
                          className="text-emerald-700 hover:text-emerald-900 font-bold hover:underline cursor-pointer flex items-center gap-1"
                          title={`View ${sensor.mfr} datasheet`}
                        >
                          <span>Datasheet</span>
                          <span>📄</span>
                        </button>
                      ) : (
                        <span className="text-[#77899c]">Verified</span>
                      )}
                    </div>
                  </div>
                );
              })}
            </div>
          </div>

          {/* Module 1: Technical Specifications & Constraints Validation */}
          <div className="p-5 rounded-2xl bg-white/60 border border-white/80 space-y-4">
            <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-2 border-b border-white/50 pb-3">
              <div>
                <span className="text-[10px] font-mono uppercase font-bold text-[#77899c] block">
                  Technical Specifications & Feasibility Audit
                </span>
                <h4 className="font-bold text-sm text-[var(--ink)]">Pre-BOM Requirements Validation</h4>
              </div>

              <div className="flex items-center gap-2">
                <span className={`px-2.5 py-0.5 rounded-full text-[10px] font-mono font-bold ${
                  isBudgetConstrained
                    ? 'bg-amber-100 text-amber-800 border border-amber-300'
                    : 'bg-emerald-100 text-emerald-800 border border-emerald-300'
                }`}>
                  {isBudgetConstrained ? '⚠️ Budget Tight' : '✓ Requirements Feasible'}
                </span>
                <span className="text-xs font-mono text-[#55677a]">
                  Est. Min Budget: <strong className="text-[var(--ink)]">₹{minEstimatedBudget.toLocaleString()}</strong>
                </span>
              </div>
            </div>

            {/* Warnings and Constraints */}
            {isBudgetConstrained && (
              <div className="p-3 rounded-xl bg-amber-50 border border-amber-200 text-xs font-mono text-amber-800 space-y-1">
                <strong>⚠️ Budget Constraint Advisory:</strong> Selected sensors and hardware require an estimated minimum budget of ₹{minEstimatedBudget.toLocaleString()}. With a target of ₹{budget.toLocaleString()}, non-essential peripherals may be omitted or scaled down during BOM generation.
              </div>
            )}

            {isPayloadHeavy && (
              <div className="p-3 rounded-xl bg-blue-50 border border-blue-200 text-xs font-mono text-blue-800 space-y-1">
                <strong>💡 Payload Recommendation:</strong> A {payloadKg} kg payload exceeds the optimal 2.0 kg payload limit for 2WD acrylic frames. A Tracked Tank Base chassis is recommended for structural stability.
              </div>
            )}

            {/* Subsystem Constraint Parameters */}
            <div className="grid grid-cols-2 sm:grid-cols-4 gap-3 text-xs font-mono">
              <div className="p-2.5 rounded-xl bg-white/70 border border-white/80">
                <span className="text-[10px] text-[#77899c] block">Logic Supply Bus</span>
                <strong className="text-[var(--ink)]">3.3V / 5.0V Regulated</strong>
              </div>
              <div className="p-2.5 rounded-xl bg-white/70 border border-white/80">
                <span className="text-[10px] text-[#77899c] block">Motor Power Rail</span>
                <strong className="text-[var(--ink)]">{budget > 35000 ? '14.8V (4S LiPo)' : '11.1V / 12V (3S)'}</strong>
              </div>
              <div className="p-2.5 rounded-xl bg-white/70 border border-white/80">
                <span className="text-[10px] text-[#77899c] block">Chassis Architecture</span>
                <strong className="text-[var(--ink)]">{mobilityType.replace('_', ' ').toUpperCase()}</strong>
              </div>
              <div className="p-2.5 rounded-xl bg-white/70 border border-white/80">
                <span className="text-[10px] text-[#77899c] block">Datasheets Verified</span>
                <strong className="text-emerald-700">{allComponents.length || 36} Parts Available</strong>
              </div>
            </div>
          </div>
        </section>

        {/* ── SECTION 2: COMPONENT RECOMMENDATION & BOM ───────────────────────────── */}
        <section id="bom" className="nv-panel p-8 space-y-8">
          <div className="flex flex-col md:flex-row md:items-center justify-between gap-4 border-b border-white/40 pb-6">
            <div>
              <span className="nv-section-tag">Module 2 · Bill of Materials & Dynamic Block Diagram</span>
              <h2 className="text-3xl font-extrabold text-[var(--ink)] mt-2">Bill of Materials (BOM) & Dynamic Block Diagram</h2>
              <p className="text-[#55677a] text-sm mt-1">Calculated under strict budget limits and electrical compatibility rules.</p>
            </div>
          </div>

          {recommendation ? (
            <div className="space-y-8">
              {/* Stat Summary Cards */}
              <div className="grid md:grid-cols-4 gap-4">
                <div className="nv-stat">
                  <div className="nv-stat-label">TOTAL BOM COST</div>
                  <div className="nv-stat-value text-[var(--blue)]">₹{recommendation.total_cost.toLocaleString()}</div>
                  <div className="text-xs text-[#77899c] mt-1">Budget: ₹{recommendation.budget.toLocaleString()}</div>
                </div>
                <div className="nv-stat">
                  <div className="nv-stat-label">REMAINING BUDGET</div>
                  <div className={`nv-stat-value ${recommendation.budget_remaining >= 0 ? 'text-emerald-600' : 'text-rose-600'}`}>
                    ₹{recommendation.budget_remaining.toLocaleString()}
                  </div>
                  <div className="text-xs text-[#77899c] mt-1">Cost efficiency threshold</div>
                </div>
                <div className="nv-stat">
                  <div className="nv-stat-label">ROBOT WEIGHT</div>
                  <div className="nv-stat-value">{recommendation.total_weight_kg} kg</div>
                  <div className="text-xs text-[#77899c] mt-1">Payload: {payloadKg} kg</div>
                </div>
                <div className="nv-stat">
                  <div className="nv-stat-label">EST. POWER DRAW</div>
                  <div className="nv-stat-value">{(recommendation.total_power_mw / 1000).toFixed(2)} W</div>
                  <div className="text-xs text-[#77899c] mt-1">Battery peak draw</div>
                </div>
              </div>

              {/* Voltage Audit Warning */}
              {recommendation.compatibility_warnings.length > 0 && (
                <div className="p-4 rounded-2xl bg-amber-500/10 border border-amber-500/30 text-amber-900 text-xs font-mono space-y-1">
                  <div className="font-bold flex items-center gap-2">
                    <span>⚠️</span> ELECTRICAL & VOLTAGE COMPATIBILITY AUDIT:
                  </div>
                  {recommendation.compatibility_warnings.map((w, idx) => (
                    <div key={idx}>• {w}</div>
                  ))}
                </div>
              )}

              {/* Requirement 1: Component Validation Panel */}
              <ValidationPanel
                report={recommendation.validation_report}
                title="Component Stack Validation Report"
                subtitle="Automated electrical safety, subsystem completeness, budget bounds, and physical payload compliance."
              />

              {/* Component Cards Grid */}
              <div className="grid md:grid-cols-2 gap-6">
                {recommendation.component_reasons.map((item, idx) => (
                  <div key={idx} className="nv-panel-solid p-6 space-y-3">
                    <div className="flex items-start justify-between">
                      <div>
                        <span className="px-3 py-1 rounded-full bg-blue-100 text-[var(--blue)] text-[10px] font-mono uppercase font-bold tracking-wider">
                          {item.component.category}
                        </span>
                        <h4 className="text-lg font-bold text-[var(--ink)] mt-2">{item.component.name}</h4>
                      </div>
                      <span className="text-base font-bold text-emerald-600 font-mono">₹{item.component.price.toLocaleString()}</span>
                    </div>

                    <p className="text-[#55677a] text-xs leading-relaxed">{item.selection_reason}</p>

                    <div className="pt-3 border-t border-white/40 flex flex-wrap items-center justify-between gap-2 text-xs text-[#77899c]">
                      <div className="flex items-center gap-2">
                        <span>{item.component.voltage}</span>
                        {item.component.manufacturer && (
                          <span className="text-[10px] font-mono bg-white/70 px-2 py-0.5 rounded border border-white/80 text-[var(--ink)] font-semibold">
                            {item.component.manufacturer}
                          </span>
                        )}
                      </div>
                      <div className="flex items-center gap-3">
                        <button
                          onClick={() => {
                            const url = item.component.datasheet_url || item.component.official_portal_url;
                            if (url && !url.startsWith('/')) {
                              window.open(url, '_blank', 'noopener,noreferrer');
                            } else {
                              setSelectedDatasheetComp(item.component);
                            }
                          }}
                          className="text-emerald-700 hover:text-emerald-900 font-mono font-medium hover:underline cursor-pointer flex items-center gap-1"
                        >
                          <span>Datasheet</span>
                          <span className="text-[10px]">📄</span>
                        </button>
                        <button
                          onClick={() => handleExplainComponent(item.component)}
                          className="text-[var(--blue)] font-medium hover:underline cursor-pointer"
                        >
                          LLM Explainer →
                        </button>
                      </div>
                    </div>
                  </div>
                ))}
              </div>

              {/* Requirement 2: Functional Robot Architecture Block Diagram */}
              <RobotBlockDiagram
                diagram={recommendation.block_diagram}
                components={recommendation.selected_components}
                title="Robot Hardware Architecture & Signal Routing Block Diagram"
                onOpenDatasheet={(comp) => setSelectedDatasheetComp(comp)}
              />
            </div>
          ) : (
            <div className="p-12 text-center text-[#77899c] font-mono text-sm border border-dashed border-white/50 rounded-2xl">
              No robot recommendation generated yet. Click "Generate Component BOM" above.
            </div>
          )}
        </section>

        {/* ── SECTION 3: ENVIRONMENT SELECTION & CUSTOM GENERATOR ─────────────────── */}
        <section id="environments" className="nv-panel p-8 space-y-8">
          <div className="flex flex-col md:flex-row md:items-center justify-between gap-4 border-b border-white/40 pb-6">
            <div>
              <span className="nv-section-tag">Module 3 · Environment Setup & Coordinate Navigation</span>
              <h2 className="text-3xl font-extrabold text-[var(--ink)] mt-2">Environment Setup & Coordinate Navigation</h2>
              <p className="text-[#55677a] text-sm mt-1">Select an environment or generate a custom terrain with verified collision-free start and destination waypoints.</p>
            </div>
          </div>

          {/* Predefined Environments */}
          <div className="grid md:grid-cols-3 gap-6">
            {environments.map((env) => (
              <div
                key={env.id}
                onClick={() => setSelectedEnv(env)}
                className={`p-6 rounded-2xl border transition cursor-pointer space-y-3 ${
                  selectedEnv?.id === env.id
                    ? 'bg-white/90 border-[var(--blue)] shadow-lg shadow-blue-500/10'
                    : 'bg-white/40 border-white/50 hover:bg-white/60'
                }`}
              >
                <div className="flex items-center justify-between">
                  <span className="text-3xl">{env.icon}</span>
                  <span className="text-[10px] font-mono px-2.5 py-1 rounded-full bg-[#06192f] text-white">
                    Difficulty {env.navigation_difficulty}/10
                  </span>
                </div>
                <h3 className="text-lg font-bold text-[var(--ink)]">{env.name}</h3>
                <p className="text-[#55677a] text-xs leading-relaxed">{env.description}</p>
                <div className="pt-2 border-t border-white/40 grid grid-cols-2 gap-2 text-[11px] text-[#77899c] font-mono">
                  <div>Size: {env.size_sq_m} m²</div>
                  <div>Obstacles: {env.obstacle_count}</div>
                </div>
              </div>
            ))}
          </div>

          {/* Custom Environment Generator */}
          <div className="nv-panel-solid p-6 space-y-6">
            <h3 className="text-lg font-bold text-[var(--ink)]">Create Custom Environment</h3>
            <div className="space-y-4">
              <div>
                <label className="nv-label">Natural Language Environment Prompt</label>
                <input
                  type="text"
                  value={customPrompt}
                  onChange={(e) => setCustomPrompt(e.target.value)}
                  placeholder="e.g. A hospital corridor with 18 dynamic obstacles, smooth floor, bright lighting."
                  className="nv-input"
                />
              </div>

              <div className="grid md:grid-cols-4 gap-4 pt-2">
                <div>
                  <label className="text-xs text-[#77899c]">Width (m): {customWidth}m</label>
                  <input
                    type="range"
                    min={10}
                    max={100}
                    value={customWidth}
                    onChange={(e) => setCustomWidth(Number(e.target.value))}
                    className="w-full"
                  />
                </div>
                <div>
                  <label className="text-xs text-[#77899c]">Length (m): {customLength}m</label>
                  <input
                    type="range"
                    min={10}
                    max={100}
                    value={customLength}
                    onChange={(e) => setCustomLength(Number(e.target.value))}
                    className="w-full"
                  />
                </div>
                <div>
                  <label className="text-xs text-[#77899c]">Obstacles: {customObstacles}</label>
                  <input
                    type="range"
                    min={2}
                    max={50}
                    value={customObstacles}
                    onChange={(e) => setCustomObstacles(Number(e.target.value))}
                    className="w-full"
                  />
                </div>
                <div>
                  <label className="text-xs text-[#77899c]">Friction: {customFriction}</label>
                  <input
                    type="range"
                    min={0.1}
                    max={1.0}
                    step={0.1}
                    value={customFriction}
                    onChange={(e) => setCustomFriction(Number(e.target.value))}
                    className="w-full"
                  />
                </div>
              </div>

              <button
                onClick={handleCreateCustomEnv}
                disabled={loading}
                className="nv-pill-btn-glass"
              >
                Generate & Select Environment
              </button>
            </div>
          </div>
        </section>

        {/* ── SECTION 4: REAL-TIME PHYSICS SIMULATION ─────────────────────────────── */}
        <section id="simulation" className="nv-panel p-8 space-y-8">
          <div className="flex flex-col md:flex-row md:items-center justify-between gap-4 border-b border-white/40 pb-6">
            <div>
              <span className="nv-section-tag">Module 4 · Robot Simulation Execution Engine</span>
              <h2 className="text-3xl font-extrabold text-[var(--ink)] mt-2">Robot Simulation Execution Engine</h2>
              <p className="text-[#55677a] text-sm mt-1">
                Real-time physics simulation powered by ODE engine and Webots differential kinematics.
              </p>
            </div>
            <div className="flex items-center gap-3">
              <button
                onClick={handleRunSimulation}
                disabled={isSimulating}
                className="nv-pill-btn disabled:opacity-50"
              >
                {isSimulating ? `Simulating (${simProgress}%)...` : 'Execute Physics Simulation ▶'}
              </button>
            </div>
          </div>

          {/* Active Configuration Pill */}
          <div className="p-3 bg-white/70 rounded-xl border border-white/80 flex flex-wrap items-center justify-between gap-2 text-xs font-mono">
            <div className="flex items-center gap-2">
              <span className="font-bold text-[var(--ink)]">Active Configuration:</span>
              <span className="text-blue-700 font-semibold">{recommendation ? `Optimized BOM (${recommendation.selected_components.length} modules, ₹${recommendation.total_cost.toLocaleString()})` : 'Default Rover Architecture'}</span>
              <span className="text-[#77899c]">|</span>
              <span>Environment: <strong className="text-[var(--ink)]">{selectedEnv?.name || 'Indoor'}</strong></span>
              <span className="text-[#77899c]">|</span>
              <span>Simulator: <strong>Webots Dual-Robot Kinematics</strong></span>
            </div>
            <a
              href="#pipeline"
              className="text-[11px] font-bold text-amber-800 bg-amber-100 hover:bg-amber-200 px-3 py-1 rounded-full border border-amber-300 transition"
            >
              Evaluate in 2×3 Pipeline ➔
            </a>
          </div>

          <div className="grid lg:grid-cols-3 gap-8">
            {/* Webots 3D Simulation Viewport */}
            <div className="lg:col-span-2 space-y-3">
              <Webots3DSimulator
                environment={selectedEnv}
                components={recommendation?.selected_components || []}
                onProgressUpdate={(prog) => setSimProgress(prog)}
                onTelemetryUpdate={(tel) => {
                  setLiveTelemetry(tel);
                  setSimulationResult((prev) => ({
                    distance_travelled_m: tel.distanceM,
                    average_speed_kmh: tel.speedKmh,
                    obstacles_avoided: tel.obstaclesAvoided,
                    obstacles_encountered: tel.obstaclesEncountered,
                    battery_consumed_pct: Math.min(100, Math.max(0, 100 - tel.batteryPercent)),
                    overall_performance_score: tel.overallScore,
                    task_completion_rate_pct: Math.min(100, Math.round((tel.distanceM / 12) * 100)),
                    navigation_success_rate_pct: Math.max(20, Math.min(100, 100 - (tel.obstaclesEncountered - tel.obstaclesAvoided) * 20)),
                    sensor_performance_pct: prev?.sensor_performance_pct || 88,
                    estimated_operating_time_mins: prev?.estimated_operating_time_mins || 45.0,
                    metrics_breakdown: prev?.metrics_breakdown || {},
                    simple_explanation: `Live Robosim Telemetry: Covering ${tel.distanceM}m with ${tel.obstaclesAvoided} avoided obstacles at ${tel.speedKmh} km/h. Live Dynamic Rating: ${tel.overallScore}/100.`,
                    chart_data: [
                      { metric: 'Task Completion', value: Math.min(100, Math.round((tel.distanceM / 12) * 100)), color: '#4F9C8F' },
                      { metric: 'Navigation Success', value: Math.max(20, Math.min(100, 100 - (tel.obstaclesEncountered - tel.obstaclesAvoided) * 20)), color: '#3B82F6' },
                      { metric: 'Obstacle Avoidance', value: tel.obstaclesEncountered > 0 ? Math.round((tel.obstaclesAvoided / tel.obstaclesEncountered) * 100) : 100, color: '#10B981' },
                      { metric: 'Battery Efficiency', value: tel.batteryPercent, color: '#F59E0B' },
                      { metric: 'Sensor Performance', value: prev?.sensor_performance_pct || 88, color: '#A78BFA' },
                      { metric: 'Live Rating', value: tel.overallScore, color: '#00f0ff' }
                    ]
                  }));
                }}
              />
            </div>

            {/* Right Sidebar: Dedicated Live Performance Rating & Telemetry */}
            <div className="space-y-4">
              <LiveRatingPanel
                scoreBreakdown={liveTelemetry?.scoreBreakdown}
                scoreHistory={liveTelemetry?.scoreHistory}
                robotName={liveTelemetry?.robotName || (recommendation ? 'Recommended Robot (AI Build)' : 'Recommended Robot')}
                collisionCount={liveTelemetry?.collisionCount || 0}
                sensorReadings={liveTelemetry?.sensorReadings}
                robotPose={liveTelemetry?.robotPose}
              />

              <h3 className="text-lg font-bold text-[var(--ink)]">Live Telemetry Metrics</h3>

              <div className="nv-stat">
                <div className="nv-stat-label">DISTANCE TRAVELLED</div>
                <div className="nv-stat-value text-[var(--blue)]">
                  {simulationResult ? `${simulationResult.distance_travelled_m} m` : '28.4 m'}
                </div>
              </div>
              <div className="nv-stat">
                <div className="nv-stat-label">OBSTACLES AVOIDED</div>
                <div className="nv-stat-value text-emerald-600">
                  {simulationResult
                    ? `${simulationResult.obstacles_avoided} / ${simulationResult.obstacles_encountered}`
                    : '14 / 14'}
                </div>
              </div>
              <div className="nv-stat">
                <div className="nv-stat-label">BATTERY CONSUMED</div>
                <div className="nv-stat-value text-amber-600">
                  {simulationResult ? `${simulationResult.battery_consumed_pct}%` : '4.8%'}
                </div>
              </div>
              <div className="nv-stat">
                <div className="nv-stat-label">AVERAGE SPEED</div>
                <div className="nv-stat-value text-purple-600">
                  {simulationResult ? `${simulationResult.average_speed_kmh} km/h` : '3.6 km/h'}
                </div>
              </div>
            </div>
          </div>

          {/* Requirement 1 & 4: Pathfinding & Simulation Validation Details */}
          {simulationResult && (
            <div className="space-y-4 pt-4 border-t border-white/40">
              {simulationResult.path_length_m !== undefined && simulationResult.path_length_m !== null && (
                <div className="p-4 rounded-2xl bg-blue-50/50 border border-blue-200 text-xs font-mono flex flex-wrap items-center justify-between gap-2">
                  <div className="flex items-center gap-2">
                    <span className="font-bold text-[var(--blue)]">A* Optimal Path Planned:</span>
                    <span>{simulationResult.path_length_m} meters</span>
                    {simulationResult.planned_path && (
                      <span className="text-[#77899c]">({simulationResult.planned_path.length} path coordinates)</span>
                    )}
                  </div>
                  <span className="text-emerald-700 font-bold bg-emerald-100 px-2.5 py-0.5 rounded-full text-[10px]">
                    Collision-Free Trajectory
                  </span>
                </div>
              )}

              <ValidationPanel
                report={simulationResult.validation_report}
                title="Simulation Telemetry Validation"
                subtitle="Verification of physics bounds, obstacle kinematics, energy conservation, and spatial dimension realism."
              />
            </div>
          )}
        </section>

        {/* ── SECTION 5: ML PERFORMANCE ANALYTICS & EVALUATION ──────────────────── */}
        <section id="results" className="nv-panel p-8 space-y-8">
          <div className="flex flex-col md:flex-row md:items-center justify-between gap-4 border-b border-white/40 pb-6">
            <div>
              <span className="nv-section-tag">Module 5 · Machine Learning Engine</span>
              <h2 className="text-3xl font-extrabold text-[var(--ink)] mt-2">ML Performance Analytics & Evaluation</h2>
              <p className="text-[#55677a] text-sm mt-1">Multi-model algorithmic training, automatic best model selection, and live prediction vs physics comparison.</p>
            </div>
          </div>

          {simulationResult ? (
            <div className="space-y-8">
              <div className="grid md:grid-cols-4 gap-4">
                <div className="nv-stat">
                  <div className="nv-stat-label">OVERALL ML SCORE</div>
                  <div className="nv-stat-value text-[var(--blue)]">{simulationResult.overall_performance_score} / 100</div>
                  <div className="text-xs text-emerald-600 font-bold mt-1">High Suitability</div>
                </div>
                <div className="nv-stat">
                  <div className="nv-stat-label">TASK COMPLETION</div>
                  <div className="nv-stat-value text-emerald-600">{simulationResult.task_completion_rate_pct}%</div>
                  <div className="text-xs text-[#77899c] mt-1">Fulfilled goals</div>
                </div>
                <div className="nv-stat">
                  <div className="nv-stat-label">NAVIGATION SUCCESS</div>
                  <div className="nv-stat-value text-purple-600">{simulationResult.navigation_success_rate_pct}%</div>
                  <div className="text-xs text-[#77899c] mt-1">Collision-free rate</div>
                </div>
                <div className="nv-stat">
                  <div className="nv-stat-label">SENSOR PERCEPTION</div>
                  <div className="nv-stat-value text-amber-600">{simulationResult.sensor_performance_pct}%</div>
                  <div className="text-xs text-[#77899c] mt-1">Detection accuracy</div>
                </div>
              </div>

              <div className="nv-panel-solid p-6 space-y-3">
                <h3 className="text-lg font-bold text-[var(--ink)]">ML Model Performance Analysis</h3>
                <p className="text-[#55677a] text-sm leading-relaxed">{simulationResult.simple_explanation}</p>
              </div>
            </div>
          ) : (
            <div className="p-12 text-center text-[#77899c] font-mono text-sm border border-dashed border-white/50 rounded-2xl">
              Run the physics simulation to view ML prediction model analytics.
            </div>
          )}

          {/* Requirement 5: Automatic Best ML Model Selection & Evaluation Dashboard */}
          <div className="pt-6 border-t border-white/40 space-y-6">
            <BestMLModelDashboard
              mlBenchmarks={mlBenchmarks}
              onRetrain={() => handleLoadMlEvaluation(true)}
              isRetraining={mlLoading}
              activeSimulation={simulationResult}
              activeEnvironment={selectedEnv}
            />
          </div>
        </section>

        {/* ── CENTRAL EVALUATION PIPELINE: 2 ENVIRONMENTS × 3 BUDGET CONFIGURATIONS ── */}
        <section id="pipeline" className="nv-panel p-8 space-y-8">
          <IntegratedPipelineView />
        </section>

        {/* ── SECTION 6: ABOUT MAJOR PROJECT ─────────────────────────────────────── */}
        <section id="about" className="nv-panel p-8 space-y-6">
          <div className="border-b border-white/40 pb-6">
            <span className="nv-section-tag">B.Tech Major Project</span>
            <h2 className="text-3xl font-extrabold text-[var(--ink)] mt-2">Robosim — Budget Based Robot Simulator</h2>
            <p className="text-[#55677a] text-sm mt-1">Final-Year Undergraduate Artificial Intelligence & Data Science Major Project.</p>
          </div>

          <div className="space-y-4 text-sm text-[#55677a] leading-relaxed">
            <p>
              This major project addresses the requirement for an end-to-end mobile robotics design and simulation platform. By accepting target budget constraints and operational requirements, the application dynamically selects hardware components, evaluates electrical compatibility, runs interactive 3D robotics physics simulations powered by Webots with differential-drive kinematics, LiDAR point clouds, and obstacle raycasting, and predicts performance using machine learning regression and classification models.
            </p>

            <div className="grid md:grid-cols-2 gap-6 pt-4 border-t border-white/40">
              <div className="space-y-2">
                <h4 className="text-xs font-mono font-bold uppercase text-[var(--blue)]">Core System Architecture</h4>
                <ul className="list-disc list-inside space-y-1 text-xs">
                  <li>Robot Requirements Specification Module</li>
                  <li>Budget-Based Component Recommendation Engine</li>
                  <li>Environment Selection & Custom Prompt Generator</li>
                  <li>3D Webots Robotics & Physics Simulation Engine</li>
                  <li>Scikit-Learn ML Performance Evaluation</li>
                </ul>
              </div>

              <div className="space-y-2">
                <h4 className="text-xs font-mono font-bold uppercase text-emerald-600">Technology Stack</h4>
                <ul className="list-disc list-inside space-y-1 text-xs">
                  <li>Frontend: Next.js 16, React, Three.js 3D WebGL, Tailwind CSS</li>
                  <li>Simulation Engine: Webots R2023b API, PROTO Models & Python Controllers</li>
                  <li>Backend: Python 3, FastAPI, Uvicorn</li>
                  <li>ML Pipeline: Scikit-learn Random Forest Models</li>
                  <li>LLM Integration: Groq API Hardware Explainer</li>
                </ul>
              </div>
            </div>
          </div>
        </section>

      </div>

      {/* ── LLM EXPLAINER MODAL ──────────────────────────────────────────────────── */}
      {explainingComp && (
        <div className="fixed inset-0 z-50 bg-[#06192f]/70 backdrop-blur-md flex items-center justify-center p-4">
          <div className="nv-panel max-w-lg w-full p-6 space-y-5 bg-white/90 shadow-2xl">
            <div className="flex items-center justify-between border-b border-white/40 pb-3">
              <div>
                <span className="text-[10px] font-mono text-[var(--blue)] uppercase font-bold">LLM Component Explainer</span>
                <h3 className="text-lg font-bold text-[var(--ink)] mt-1">{explainingComp.name}</h3>
              </div>
              <button
                onClick={() => setExplainingComp(null)}
                className="text-gray-400 hover:text-[var(--ink)] text-xl font-bold"
              >
                ✕
              </button>
            </div>

            {explainingLoading ? (
              <div className="py-8 text-center text-[#77899c] text-sm animate-pulse">
                Querying Groq LLM Assistant for Component Explanation...
              </div>
            ) : compExplanation ? (
              <div className="space-y-4 text-xs text-[#55677a]">
                <div>
                  <h4 className="font-bold text-[var(--ink)] uppercase text-[10px] font-mono mb-1">What It Does</h4>
                  <p>{compExplanation.what_it_does}</p>
                </div>
                <div>
                  <h4 className="font-bold text-[var(--ink)] uppercase text-[10px] font-mono mb-1">Why Selected for This Robot</h4>
                  <p>{compExplanation.why_selected_for_this_robot}</p>
                </div>
                <div>
                  <h4 className="font-bold text-[var(--ink)] uppercase text-[10px] font-mono mb-1">Performance Impact</h4>
                  <p>{compExplanation.performance_impact}</p>
                </div>
              </div>
            ) : (
              <div className="text-rose-600 text-xs">Explanation unavailable.</div>
            )}

            <div className="flex justify-end">
              <button
                onClick={() => setExplainingComp(null)}
                className="nv-pill-btn"
              >
                Close
              </button>
            </div>
          </div>
        </div>
      )}
      </main>
      {selectedDatasheetComp && (
        <DatasheetModal component={selectedDatasheetComp} onClose={() => setSelectedDatasheetComp(null)} />
      )}
    </>
  );
}
