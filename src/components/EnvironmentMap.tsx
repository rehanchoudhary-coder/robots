'use client';

import React, { useRef, useEffect, useState, useMemo } from 'react';
import { EnvironmentItem, WaypointItem } from '@/lib/api';

interface EnvironmentMapProps {
  environment: EnvironmentItem;
  startCoords: [number, number];
  goalCoords: [number, number];
  plannedPath?: number[][];
  onSelectCoords?: (point: [number, number], target: 'start' | 'goal') => void;
  validationError?: string | null;
}

export default function EnvironmentMap({
  environment,
  startCoords,
  goalCoords,
  plannedPath,
  onSelectCoords,
  validationError,
}: EnvironmentMapProps) {
  const canvasRef = useRef<HTMLCanvasElement | null>(null);
  const [activeTarget, setActiveTarget] = useState<'start' | 'goal'>('start');
  const [hoveredCell, setHoveredCell] = useState<{ x: number; y: number } | null>(null);

  const GRID_COLS = 30;
  const GRID_ROWS = 20;

  // Deterministic obstacle grid matching backend
  const obstacles = useMemo(() => {
    const obsSet = new Set<string>();
    if (environment.id === 'agricultural_field') {
      for (let x = 5; x < 25; x += 4) {
        for (let y = 4; y < 18; y += 3) {
          obsSet.add(`${x},${y}`);
        }
      }
    } else if (environment.id === 'hospital') {
      for (let x = 4; x < 25; x += 5) {
        for (let y = 3; y < 16; y += 4) {
          obsSet.add(`${x},${y}`);
        }
      }
    } else {
      const count = environment.obstacle_count || 15;
      const stepX = Math.max(2, Math.floor(30 / Math.max(2, Math.floor(Math.sqrt(count)))));
      const stepY = Math.max(2, Math.floor(20 / Math.max(2, Math.floor(Math.sqrt(count)))));
      for (let ox = 3; ox < 27; ox += stepX) {
        for (let oy = 3; oy < 17; oy += stepY) {
          obsSet.add(`${ox},${oy}`);
        }
      }
    }
    return obsSet;
  }, [environment.id, environment.obstacle_count]);

  const isObstacle = (x: number, y: number) => obstacles.has(`${x},${y}`);

  // Canvas drawing
  useEffect(() => {
    const canvas = canvasRef.current;
    if (!canvas) return;
    const ctx = canvas.getContext('2d');
    if (!ctx) return;

    const width = canvas.width;
    const height = canvas.height;
    const cellW = width / GRID_COLS;
    const cellH = height / GRID_ROWS;

    ctx.clearRect(0, 0, width, height);

    // 1. Background Fill based on environment theme
    if (environment.id === 'agricultural_field') {
      ctx.fillStyle = '#f4fbf7';
    } else if (environment.id === 'hospital') {
      ctx.fillStyle = '#f8f7fd';
    } else {
      ctx.fillStyle = '#f9fafb';
    }
    ctx.fillRect(0, 0, width, height);

    // 2. Grid lines
    ctx.strokeStyle = environment.id === 'agricultural_field'
      ? 'rgba(16, 185, 129, 0.15)'
      : environment.id === 'hospital'
      ? 'rgba(167, 139, 250, 0.2)'
      : 'rgba(6, 25, 47, 0.08)';
    ctx.lineWidth = 1;

    for (let c = 0; c <= GRID_COLS; c++) {
      ctx.beginPath();
      ctx.moveTo(c * cellW, 0);
      ctx.lineTo(c * cellW, height);
      ctx.stroke();
    }
    for (let r = 0; r <= GRID_ROWS; r++) {
      ctx.beginPath();
      ctx.moveTo(0, r * cellH);
      ctx.lineTo(width, r * cellH);
      ctx.stroke();
    }

    // 3. Draw Obstacles
    obstacles.forEach((key) => {
      const [ox, oy] = key.split(',').map(Number);
      if (environment.id === 'agricultural_field') {
        // Agricultural foliage / trench obstacle
        ctx.fillStyle = 'rgba(5, 150, 105, 0.65)';
        ctx.fillRect(ox * cellW + 1, oy * cellH + 1, cellW - 2, cellH - 2);
        ctx.strokeStyle = '#047857';
        ctx.strokeRect(ox * cellW + 1, oy * cellH + 1, cellW - 2, cellH - 2);
      } else if (environment.id === 'hospital') {
        // Hospital partition wall / isolation barrier
        ctx.fillStyle = 'rgba(139, 92, 246, 0.65)';
        ctx.fillRect(ox * cellW + 1, oy * cellH + 1, cellW - 2, cellH - 2);
        ctx.strokeStyle = '#7c3aed';
        ctx.strokeRect(ox * cellW + 1, oy * cellH + 1, cellW - 2, cellH - 2);
      } else {
        ctx.fillStyle = 'rgba(239, 68, 68, 0.5)';
        ctx.fillRect(ox * cellW + 1, oy * cellH + 1, cellW - 2, cellH - 2);
      }
    });

    // 4. Draw Planned Path (if available)
    if (plannedPath && plannedPath.length > 1) {
      ctx.beginPath();
      ctx.strokeStyle = '#1169dc';
      ctx.lineWidth = 3;
      ctx.setLineDash([4, 2]);

      plannedPath.forEach((pt, idx) => {
        const px = (pt[0] + 0.5) * cellW;
        const py = (pt[1] + 0.5) * cellH;
        if (idx === 0) {
          ctx.moveTo(px, py);
        } else {
          ctx.lineTo(px, py);
        }
      });
      ctx.stroke();
      ctx.setLineDash([]);

      // Small waydots along planned path
      plannedPath.forEach((pt) => {
        const px = (pt[0] + 0.5) * cellW;
        const py = (pt[1] + 0.5) * cellH;
        ctx.fillStyle = '#1169dc';
        ctx.beginPath();
        ctx.arc(px, py, 2.5, 0, Math.PI * 2);
        ctx.fill();
      });
    }

    // 5. Predefined Waypoints
    if (environment.predefined_waypoints) {
      environment.predefined_waypoints.forEach((wp) => {
        const wx = (wp.x + 0.5) * cellW;
        const wy = (wp.y + 0.5) * cellH;
        ctx.fillStyle = 'rgba(6, 25, 47, 0.7)';
        ctx.beginPath();
        ctx.arc(wx, wy, 4, 0, Math.PI * 2);
        ctx.fill();

        ctx.fillStyle = '#55677a';
        ctx.font = 'bold 9px monospace';
        ctx.fillText(wp.name.slice(0, 10), wx + 6, wy - 3);
      });
    }

    // 6. Draw Start Point
    const sx = (startCoords[0] + 0.5) * cellW;
    const sy = (startCoords[1] + 0.5) * cellH;

    // Glowing halo for start
    ctx.fillStyle = 'rgba(16, 185, 129, 0.3)';
    ctx.beginPath();
    ctx.arc(sx, sy, 12, 0, Math.PI * 2);
    ctx.fill();

    ctx.fillStyle = '#10B981';
    ctx.beginPath();
    ctx.arc(sx, sy, 7, 0, Math.PI * 2);
    ctx.fill();
    ctx.strokeStyle = '#ffffff';
    ctx.lineWidth = 2;
    ctx.stroke();

    ctx.fillStyle = '#065f46';
    ctx.font = 'bold 10px monospace';
    ctx.fillText(`START (${startCoords[0]},${startCoords[1]})`, sx + 10, sy + 4);

    // 7. Draw Goal Point
    const gx = (goalCoords[0] + 0.5) * cellW;
    const gy = (goalCoords[1] + 0.5) * cellH;

    // Glowing halo for goal
    ctx.fillStyle = 'rgba(239, 68, 68, 0.3)';
    ctx.beginPath();
    ctx.arc(gx, gy, 12, 0, Math.PI * 2);
    ctx.fill();

    ctx.fillStyle = '#EF4444';
    ctx.beginPath();
    ctx.arc(gx, gy, 7, 0, Math.PI * 2);
    ctx.fill();
    ctx.strokeStyle = '#ffffff';
    ctx.lineWidth = 2;
    ctx.stroke();

    ctx.fillStyle = '#991b1b';
    ctx.font = 'bold 10px monospace';
    ctx.fillText(`GOAL (${goalCoords[0]},${goalCoords[1]})`, gx + 10, gy + 4);

    // 8. Draw hover indicator
    if (hoveredCell) {
      ctx.strokeStyle = activeTarget === 'start' ? '#10B981' : '#EF4444';
      ctx.lineWidth = 2;
      ctx.strokeRect(hoveredCell.x * cellW, hoveredCell.y * cellH, cellW, cellH);
    }
  }, [environment, startCoords, goalCoords, plannedPath, hoveredCell, activeTarget, obstacles]);

  // Handle canvas click to place start or goal
  const handleCanvasClick = (e: React.MouseEvent<HTMLCanvasElement>) => {
    const canvas = canvasRef.current;
    if (!canvas || !onSelectCoords) return;

    const rect = canvas.getBoundingClientRect();
    const xRatio = (e.clientX - rect.left) / rect.width;
    const yRatio = (e.clientY - rect.top) / rect.height;

    const gridX = Math.min(GRID_COLS - 1, Math.max(0, Math.floor(xRatio * GRID_COLS)));
    const gridY = Math.min(GRID_ROWS - 1, Math.max(0, Math.floor(yRatio * GRID_ROWS)));

    onSelectCoords([gridX, gridY], activeTarget);
  };

  const handleMouseMove = (e: React.MouseEvent<HTMLCanvasElement>) => {
    const canvas = canvasRef.current;
    if (!canvas) return;

    const rect = canvas.getBoundingClientRect();
    const xRatio = (e.clientX - rect.left) / rect.width;
    const yRatio = (e.clientY - rect.top) / rect.height;

    const gridX = Math.min(GRID_COLS - 1, Math.max(0, Math.floor(xRatio * GRID_COLS)));
    const gridY = Math.min(GRID_ROWS - 1, Math.max(0, Math.floor(yRatio * GRID_ROWS)));

    setHoveredCell({ x: gridX, y: gridY });
  };

  const handleMouseLeave = () => {
    setHoveredCell(null);
  };

  return (
    <div className="space-y-3">
      {/* Target Selector Toolbar */}
      <div className="flex flex-wrap items-center justify-between gap-2 pb-2">
        <div className="flex items-center gap-2">
          <span className="text-xs font-mono font-bold text-[#55677a]">Map Click Mode:</span>
          <button
            type="button"
            onClick={() => setActiveTarget('start')}
            className={`px-3 py-1 rounded-lg text-xs font-mono font-bold transition flex items-center gap-1.5 ${
              activeTarget === 'start'
                ? 'bg-emerald-600 text-white shadow-sm'
                : 'bg-white/80 text-[#55677a] hover:bg-white'
            }`}
          >
            <span className="w-2 h-2 rounded-full bg-emerald-400"></span> Set Starting Point
          </button>
          <button
            type="button"
            onClick={() => setActiveTarget('goal')}
            className={`px-3 py-1 rounded-lg text-xs font-mono font-bold transition flex items-center gap-1.5 ${
              activeTarget === 'goal'
                ? 'bg-rose-600 text-white shadow-sm'
                : 'bg-white/80 text-[#55677a] hover:bg-white'
            }`}
          >
            <span className="w-2 h-2 rounded-full bg-rose-400"></span> Set Destination / Goal
          </button>
        </div>

        {hoveredCell && (
          <span className="text-xs font-mono text-[#55677a] bg-white/70 px-2.5 py-0.5 rounded-md border border-white/60">
            Grid: ({hoveredCell.x}, {hoveredCell.y}) {isObstacle(hoveredCell.x, hoveredCell.y) ? '⚠️ [Obstacle]' : '✓ [Passable]'}
          </span>
        )}
      </div>

      {/* Interactive Canvas */}
      <div className="relative border border-white/70 rounded-2xl overflow-hidden shadow-inner bg-white/40">
        <canvas
          ref={canvasRef}
          width={720}
          height={400}
          onClick={handleCanvasClick}
          onMouseMove={handleMouseMove}
          onMouseLeave={handleMouseLeave}
          className="w-full h-auto cursor-crosshair block"
        />

        {/* Floating Coordinates Tag */}
        <div className="absolute top-2 left-2 bg-[#06192f]/80 backdrop-blur-md text-white text-[10px] font-mono px-2.5 py-1 rounded-lg shadow-sm">
          Map Dimensions: 30 × 20 Grid ({environment.size_sq_m} m²)
        </div>
      </div>

      {/* Map Legend */}
      <div className="flex flex-wrap items-center gap-4 text-[11px] font-mono text-[#55677a] pt-1">
        <div className="flex items-center gap-1.5">
          <span className="w-3 h-3 rounded-full bg-emerald-500 inline-block"></span> Start Point ({startCoords[0]}, {startCoords[1]})
        </div>
        <div className="flex items-center gap-1.5">
          <span className="w-3 h-3 rounded-full bg-rose-500 inline-block"></span> Destination ({goalCoords[0]}, {goalCoords[1]})
        </div>
        <div className="flex items-center gap-1.5">
          <span className={`w-3 h-3 rounded inline-block ${
            environment.id === 'agricultural_field' ? 'bg-emerald-700/80' : environment.id === 'hospital' ? 'bg-purple-600/80' : 'bg-red-500/60'
          }`}></span> {environment.id === 'agricultural_field' ? 'Crop Rows & Trenches' : environment.id === 'hospital' ? 'Partitions & Kiosks' : 'Static Obstacles'}
        </div>
        <div className="flex items-center gap-1.5">
          <span className="w-2.5 h-2.5 rounded-full bg-[#06192f] inline-block"></span> Predefined Waypoints
        </div>
        {plannedPath && (
          <div className="flex items-center gap-1.5">
            <span className="w-4 h-0.5 bg-blue-600 inline-block border-t-2 border-dashed border-blue-600"></span> A* Traversed Path ({plannedPath.length} steps)
          </div>
        )}
      </div>

      {validationError && (
        <div className="p-3 rounded-xl bg-rose-50 border border-rose-200 text-rose-800 text-xs font-mono">
          ✕ {validationError}
        </div>
      )}
    </div>
  );
}
