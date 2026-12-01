'use client';

import { Award, ShieldCheck, Zap, TrendingUp, Crosshair, Radio, AlertTriangle } from 'lucide-react';
import { ScoreBreakdown } from '@/lib/robotSimulationEngine';

export interface LiveRatingPanelProps {
  scoreBreakdown?: ScoreBreakdown | null;
  scoreHistory?: Array<{ timeSec: number; score: number }>;
  robotName?: string;
  collisionCount?: number;
  sensorReadings?: { front: number; left: number; right: number };
  robotPose?: { x: number; z: number; headingDeg: number };
}

export default function LiveRatingPanel({
  scoreBreakdown,
  scoreHistory = [],
  robotName = 'Recommended Robot (AI Build)',
  collisionCount = 0,
  sensorReadings,
  robotPose,
}: LiveRatingPanelProps) {
  const score = scoreBreakdown || {
    navigation: 95,
    safety: 100,
    goalProgress: 20,
    stability: 92,
    energyEfficiency: 90,
    composite: 82,
    isWarmup: false,
    statusLabel: 'Navigating Planned Waypoints',
  };

  return (
    <div className="nv-panel-solid p-5 rounded-3xl space-y-4 border border-white/80 bg-white/75 backdrop-blur-md shadow-lg text-[#071B32]">
      {/* ── Header: Title & Overall Score ── */}
      <div className="flex items-center justify-between border-b border-blue-100 pb-3">
        <div className="flex items-center gap-2">
          <div className="p-2 rounded-xl bg-blue-50 border border-blue-200/80 text-[#1169dc]">
            <Award className="w-4 h-4" />
          </div>
          <div>
            <span className="text-[10px] font-mono uppercase tracking-wider text-[#1169dc] font-bold block">
              Live Performance Rating
            </span>
            <h4 className="text-sm font-bold text-[#071B32] truncate max-w-[190px]">
              {robotName}
            </h4>
          </div>
        </div>

        <div className="text-right">
          <div className="text-xs font-mono text-[#536A82]">SCORE</div>
          <div className="text-2xl font-extrabold text-[#071B32] font-mono tracking-tight">
            {score.isWarmup ? (
              <span className="text-xs text-amber-600 animate-pulse">Calculating...</span>
            ) : (
              <span>{score.composite}<small className="text-xs text-[#536A82] font-normal">/100</small></span>
            )}
          </div>
        </div>
      </div>

      {/* ── Status Banner ── */}
      <div className="flex items-center justify-between px-3 py-1.5 rounded-xl bg-white/70 border border-white/90 font-mono text-[11px] shadow-sm">
        <span className="text-[#536A82]">STATUS:</span>
        <span className={`font-semibold flex items-center gap-1.5 ${
          collisionCount > 0 ? 'text-rose-600' : score.isWarmup ? 'text-amber-600' : 'text-emerald-700'
        }`}>
          <span className={`w-1.5 h-1.5 rounded-full ${collisionCount > 0 ? 'bg-rose-500 animate-ping' : 'bg-emerald-500'}`} />
          {score.statusLabel}
        </span>
      </div>

      {/* ── 5 Weighted Scoring Factor Progress Bars ── */}
      <div className="space-y-2.5 font-mono text-xs">
        {/* 1. Navigation Efficiency (25%) */}
        <div>
          <div className="flex justify-between items-center text-[#071B32] text-[11px] mb-1 font-medium">
            <span className="flex items-center gap-1.5">
              <Crosshair className="w-3 h-3 text-[#1169dc]" />
              Navigation Efficiency (25%)
            </span>
            <span className="font-bold text-[#1169dc]">{score.navigation}%</span>
          </div>
          <div className="w-full h-1.5 bg-blue-100/70 rounded-full overflow-hidden">
            <div
              className="h-full bg-[#1169dc] transition-all duration-300 rounded-full"
              style={{ width: `${score.navigation}%` }}
            />
          </div>
        </div>

        {/* 2. Obstacle Avoidance / Safety (25%) */}
        <div>
          <div className="flex justify-between items-center text-[#071B32] text-[11px] mb-1 font-medium">
            <span className="flex items-center gap-1.5">
              <ShieldCheck className="w-3 h-3 text-emerald-600" />
              Obstacle Safety (25%)
            </span>
            <span className={`font-bold ${score.safety < 70 ? 'text-rose-600' : 'text-emerald-700'}`}>
              {score.safety}%
            </span>
          </div>
          <div className="w-full h-1.5 bg-blue-100/70 rounded-full overflow-hidden">
            <div
              className={`h-full transition-all duration-300 rounded-full ${
                score.safety < 70 ? 'bg-rose-500' : 'bg-emerald-500'
              }`}
              style={{ width: `${score.safety}%` }}
            />
          </div>
        </div>

        {/* 3. Goal Progress (20%) */}
        <div>
          <div className="flex justify-between items-center text-[#071B32] text-[11px] mb-1 font-medium">
            <span className="flex items-center gap-1.5">
              <TrendingUp className="w-3 h-3 text-purple-600" />
              Goal Progress (20%)
            </span>
            <span className="font-bold text-purple-700">{score.goalProgress}%</span>
          </div>
          <div className="w-full h-1.5 bg-blue-100/70 rounded-full overflow-hidden">
            <div
              className="h-full bg-purple-500 transition-all duration-300 rounded-full"
              style={{ width: `${score.goalProgress}%` }}
            />
          </div>
        </div>

        {/* 4. Movement Stability (15%) */}
        <div>
          <div className="flex justify-between items-center text-[#071B32] text-[11px] mb-1 font-medium">
            <span className="flex items-center gap-1.5">
              <Crosshair className="w-3 h-3 text-amber-600" />
              Movement Stability (15%)
            </span>
            <span className="font-bold text-amber-700">{score.stability}%</span>
          </div>
          <div className="w-full h-1.5 bg-blue-100/70 rounded-full overflow-hidden">
            <div
              className="h-full bg-amber-500 transition-all duration-300 rounded-full"
              style={{ width: `${score.stability}%` }}
            />
          </div>
        </div>

        {/* 5. Energy Efficiency (15%) */}
        <div>
          <div className="flex justify-between items-center text-[#071B32] text-[11px] mb-1 font-medium">
            <span className="flex items-center gap-1.5">
              <Zap className="w-3 h-3 text-emerald-600" />
              Energy Efficiency (15%)
            </span>
            <span className="font-bold text-emerald-700">{score.energyEfficiency}%</span>
          </div>
          <div className="w-full h-1.5 bg-blue-100/70 rounded-full overflow-hidden">
            <div
              className="h-full bg-emerald-500 transition-all duration-300 rounded-full"
              style={{ width: `${score.energyEfficiency}%` }}
            />
          </div>
        </div>
      </div>

      {/* ── Score Trend Live Sparkline Graph ── */}
      {scoreHistory.length > 2 && (
        <div className="pt-2 border-t border-blue-100">
          <div className="flex justify-between items-center text-[10px] font-mono text-[#536A82] mb-1 font-medium">
            <span>Score Trend Evolution</span>
            <span className="text-[#1169dc] font-semibold">Live 10Hz Tracking</span>
          </div>
          <svg className="w-full h-7 overflow-visible bg-white/80 rounded-xl p-1 border border-blue-100 shadow-inner" viewBox="0 0 100 24" preserveAspectRatio="none">
            <polyline
              fill="none"
              stroke="#1169dc"
              strokeWidth="2"
              points={scoreHistory
                .map((pt, i, arr) => `${(i / (arr.length - 1)) * 100},${24 - (pt.score / 100) * 22}`)
                .join(' ')}
            />
          </svg>
        </div>
      )}

      {/* ── Live Sensor Proximity Readings ── */}
      {sensorReadings && (
        <div className="pt-2 border-t border-blue-100">
          <div className="flex items-center justify-between text-[10px] font-mono text-[#536A82] mb-1.5">
            <span className="flex items-center gap-1 text-[#1169dc] font-bold">
              <Radio className="w-3 h-3 animate-pulse" />
              Active Distance Sensors
            </span>
            <span>Collisions: <strong className={collisionCount > 0 ? 'text-rose-600' : 'text-emerald-700'}>{collisionCount}</strong></span>
          </div>
          <div className="grid grid-cols-3 gap-1.5 font-mono text-[10px] text-center">
            <div className="p-1 rounded-xl bg-white/80 border border-white/90 shadow-sm">
              <span className="text-[#536A82] block text-[9px]">LEFT</span>
              <strong className="text-[#071B32]">{sensorReadings.left} cm</strong>
            </div>
            <div className={`p-1 rounded-xl border ${
              sensorReadings.front < 80 ? 'bg-rose-50 border-rose-300 text-rose-700 font-bold' : 'bg-white/80 border-white/90 text-[#071B32] shadow-sm'
            }`}>
              <span className="text-[#536A82] block text-[9px]">FRONT</span>
              <strong>{sensorReadings.front} cm</strong>
            </div>
            <div className="p-1 rounded-xl bg-white/80 border border-white/90 shadow-sm">
              <span className="text-[#536A82] block text-[9px]">RIGHT</span>
              <strong className="text-[#071B32]">{sensorReadings.right} cm</strong>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
