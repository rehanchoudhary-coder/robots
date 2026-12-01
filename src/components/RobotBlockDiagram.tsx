'use client';

import React, { useState } from 'react';
import { BlockDiagram, ComponentItem, BlockDiagramEdge } from '@/lib/api';

interface RobotBlockDiagramProps {
  diagram?: BlockDiagram | null;
  components?: ComponentItem[];
  title?: string;
  onOpenDatasheet?: (comp: ComponentItem) => void;
}

export default function RobotBlockDiagram({
  diagram,
  components = [],
  title = 'Functional Robot Architecture Block Diagram',
  onOpenDatasheet
}: RobotBlockDiagramProps) {
  const [selectedSubsystem, setSelectedSubsystem] = useState<string | null>(null);
  const [activeEdgeType, setActiveEdgeType] = useState<string>('all');
  const [hoveredNode, setHoveredNode] = useState<string | null>(null);
  const [viewMode, setViewMode] = useState<'schematic' | 'cards'>('schematic');

  if (!diagram || !diagram.subsystems) {
    return (
      <div className="nv-panel-solid p-8 text-center text-[#77899c] font-mono text-xs border border-dashed border-white/50 rounded-2xl">
        Generate component recommendation to view the functional robot architecture diagram.
      </div>
    );
  }

  const subsystemList = Object.values(diagram.subsystems);

  const edgeTypes = [
    { id: 'all', label: 'All Signal Flows', color: '#1169dc' },
    { id: 'power', label: 'Power Rails (VCC / GND)', color: '#EF4444' },
    { id: 'control_pwm', label: 'PWM & Direction Control', color: '#3B82F6' },
    { id: 'sensor_data', label: 'Sensor Perception Buses', color: '#10B981' },
    { id: 'telemetry', label: 'Telemetry & Serial RF', color: '#8B5CF6' },
  ];

  const filteredEdges = activeEdgeType === 'all'
    ? diagram.edges
    : diagram.edges.filter((e) => {
        if (activeEdgeType === 'power') return e.type === 'power';
        if (activeEdgeType === 'control_pwm') return e.type === 'control_pwm';
        if (activeEdgeType === 'sensor_data') return ['data_i2c', 'data_uart', 'data_spi', 'gpio'].includes(e.type);
        if (activeEdgeType === 'telemetry') return ['telemetry', 'serial_bridge'].includes(e.type);
        return true;
      });

  const valStatus = diagram.validation_status || 'PASSED';
  const statusBadge = valStatus === 'PASSED'
    ? 'bg-emerald-500/15 text-emerald-700 border-emerald-500/30'
    : valStatus === 'WARNING'
    ? 'bg-amber-500/15 text-amber-700 border-amber-500/30'
    : 'bg-rose-500/15 text-rose-700 border-rose-500/30';

  // Subsystem block layout definition for visual schematic view
  const schematicLayout = [
    {
      id: 'power',
      name: 'Power Supply & Regulation',
      subsystem: diagram.subsystems['power'],
      icon: '⚡',
      color: '#F59E0B',
      borderColor: 'border-amber-400',
      bgGradient: 'from-amber-50/70 to-amber-100/30',
      role: 'Energy Source & Voltage Conversion'
    },
    {
      id: 'control',
      name: 'Brain / Main Controller',
      subsystem: diagram.subsystems['control'],
      icon: '🧠',
      color: '#3B82F6',
      borderColor: 'border-blue-400',
      bgGradient: 'from-blue-50/70 to-blue-100/30',
      role: 'Master Processing & Navigation Stack'
    },
    {
      id: 'communication',
      name: 'Wireless Telemetry & Comms',
      subsystem: diagram.subsystems['communication'],
      icon: '📡',
      color: '#8B5CF6',
      borderColor: 'border-purple-400',
      bgGradient: 'from-purple-50/70 to-purple-100/30',
      role: 'Remote Command & Telemetry Link'
    },
    {
      id: 'sensors',
      name: 'Perception & Sensors',
      subsystem: diagram.subsystems['sensors'],
      icon: '👁️',
      color: '#10B981',
      borderColor: 'border-emerald-400',
      bgGradient: 'from-emerald-50/70 to-emerald-100/30',
      role: 'Obstacle Detection, Distance & IMU'
    },
    {
      id: 'driver',
      name: 'Motor Driver & Power Stage',
      subsystem: diagram.subsystems['driver'],
      icon: '🎛️',
      color: '#6366F1',
      borderColor: 'border-indigo-400',
      bgGradient: 'from-indigo-50/70 to-indigo-100/30',
      role: 'H-Bridge High-Current Switch'
    },
    {
      id: 'actuators',
      name: 'Motors & Actuators',
      subsystem: diagram.subsystems['actuators'],
      icon: '⚙️',
      color: '#EC4899',
      borderColor: 'border-pink-400',
      bgGradient: 'from-pink-50/70 to-pink-100/30',
      role: 'Physical Locomotion & Drive Train'
    }
  ];

  return (
    <div className="nv-panel-solid p-6 space-y-6 rounded-2xl border border-white/50">
      {/* ── HEADER: Title, Stats & View Mode Toggle ───────────────────────── */}
      <div className="flex flex-col md:flex-row md:items-center justify-between gap-4 pb-4 border-b border-white/40">
        <div>
          <div className="flex items-center gap-2">
            <span className="text-[10px] font-mono font-bold uppercase tracking-wider text-[var(--blue)]">
              Dynamic Architecture Visualizer
            </span>
            <span className={`px-2 py-0.5 text-[10px] font-bold font-mono rounded-full border ${statusBadge}`}>
              {valStatus}
            </span>
          </div>
          <h3 className="text-xl font-bold text-[var(--ink)] mt-1">{title}</h3>
          <p className="text-[#55677a] text-xs mt-0.5">{diagram.architecture_summary}</p>
        </div>

        {/* View mode toggle button */}
        <div className="flex items-center gap-2 self-start md:self-auto">
          <div className="bg-white/60 p-1 rounded-xl border border-white/80 flex items-center gap-1">
            <button
              onClick={() => setViewMode('schematic')}
              className={`px-3 py-1 text-xs font-mono font-bold rounded-lg transition ${
                viewMode === 'schematic'
                  ? 'bg-[var(--blue)] text-white shadow-sm'
                  : 'text-[#55677a] hover:text-[var(--ink)]'
              }`}
            >
              Schematic Flow
            </button>
            <button
              onClick={() => setViewMode('cards')}
              className={`px-3 py-1 text-xs font-mono font-bold rounded-lg transition ${
                viewMode === 'cards'
                  ? 'bg-[var(--blue)] text-white shadow-sm'
                  : 'text-[#55677a] hover:text-[var(--ink)]'
              }`}
            >
              Subsystem Cards
            </button>
          </div>
        </div>
      </div>

      {/* ── FLOW CATEGORY SUMMARY STATS ──────────────────────────────────── */}
      {diagram.flow_summary && (
        <div className="grid grid-cols-2 sm:grid-cols-5 gap-2.5">
          <div className="p-2.5 rounded-xl bg-red-50/70 border border-red-200/60 flex items-center justify-between">
            <div>
              <div className="text-[9px] font-mono uppercase text-red-700 font-bold">Power Rails</div>
              <div className="text-base font-extrabold text-red-600 font-mono">{diagram.flow_summary.power_rails}</div>
            </div>
            <span className="text-lg">⚡</span>
          </div>
          <div className="p-2.5 rounded-xl bg-blue-50/70 border border-blue-200/60 flex items-center justify-between">
            <div>
              <div className="text-[9px] font-mono uppercase text-blue-700 font-bold">Control PWM</div>
              <div className="text-base font-extrabold text-blue-600 font-mono">{diagram.flow_summary.pwm_control}</div>
            </div>
            <span className="text-lg">🎛️</span>
          </div>
          <div className="p-2.5 rounded-xl bg-emerald-50/70 border border-emerald-200/60 flex items-center justify-between">
            <div>
              <div className="text-[9px] font-mono uppercase text-emerald-700 font-bold">Perception Buses</div>
              <div className="text-base font-extrabold text-emerald-600 font-mono">{diagram.flow_summary.sensor_data}</div>
            </div>
            <span className="text-lg">👁️</span>
          </div>
          <div className="p-2.5 rounded-xl bg-purple-50/70 border border-purple-200/60 flex items-center justify-between">
            <div>
              <div className="text-[9px] font-mono uppercase text-purple-700 font-bold">Telemetry Links</div>
              <div className="text-base font-extrabold text-purple-600 font-mono">{diagram.flow_summary.telemetry_rf}</div>
            </div>
            <span className="text-lg">📡</span>
          </div>
          <div className="p-2.5 rounded-xl bg-slate-50/70 border border-slate-200/60 flex items-center justify-between col-span-2 sm:col-span-1">
            <div>
              <div className="text-[9px] font-mono uppercase text-slate-700 font-bold">Active Subsystems</div>
              <div className="text-base font-extrabold text-slate-700 font-mono">{subsystemList.length}</div>
            </div>
            <span className="text-lg">⚙️</span>
          </div>
        </div>
      )}

      {/* ── ARCHITECTURAL WARNINGS & MISSING SUBSYSTEM NOTIFICATIONS ─────── */}
      {diagram.missing_subsystems && diagram.missing_subsystems.length > 0 && (
        <div className="p-3.5 rounded-xl bg-amber-50/80 border border-amber-300 text-xs font-mono space-y-1.5">
          <div className="font-bold text-amber-900 flex items-center gap-1.5 text-xs">
            <span>⚠️</span> Architectural Deficiencies Detected:
          </div>
          <div className="space-y-1">
            {diagram.missing_subsystems.map((m, idx) => (
              <div key={idx} className="text-amber-800 flex items-start gap-1.5 text-[11px] leading-relaxed">
                <span className="font-bold">• [{m.severity}]</span>
                <span>{m.message}</span>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Filter edge type pills */}
      <div className="flex flex-wrap items-center gap-1.5 pt-1">
        <span className="text-[10px] font-mono uppercase font-bold text-[#77899c] mr-1">Filter Signal Bus:</span>
        {edgeTypes.map((t) => (
          <button
            key={t.id}
            onClick={() => setActiveEdgeType(t.id)}
            className={`px-2.5 py-1 text-[10px] font-mono rounded-full border transition cursor-pointer ${
              activeEdgeType === t.id
                ? 'bg-[var(--ink)] text-white border-[var(--ink)] shadow-sm'
                : 'bg-white/60 text-[#55677a] border-white/80 hover:bg-white'
            }`}
          >
            {t.label}
          </button>
        ))}
      </div>

      {/* ── VIEW MODE 1: INTERACTIVE ENGINEERING SCHEMATIC FLOW ──────────── */}
      {viewMode === 'schematic' ? (
        <div className="space-y-4">
          <div className="grid grid-cols-1 md:grid-cols-3 gap-4 relative">
            {schematicLayout.map((block) => {
              const sub = block.subsystem;
              const hasComponents = sub && sub.components && sub.components.length > 0;
              const isSelected = selectedSubsystem === block.id;

              return (
                <div
                  key={block.id}
                  onClick={() => setSelectedSubsystem(isSelected ? null : block.id)}
                  className={`p-4 rounded-2xl border transition relative overflow-hidden flex flex-col justify-between ${
                    hasComponents
                      ? `bg-gradient-to-br ${block.bgGradient} ${block.borderColor} shadow-sm hover:shadow-md cursor-pointer`
                      : 'bg-gray-50/60 border-dashed border-gray-300 opacity-60'
                  } ${isSelected ? 'ring-2 ring-[var(--blue)] shadow-md' : ''}`}
                >
                  <div>
                    {/* Block Header */}
                    <div className="flex items-start justify-between gap-2 pb-2 border-b border-white/50">
                      <div className="flex items-center gap-2">
                        <span className="text-2xl p-1.5 rounded-xl bg-white/80 shadow-xs">{block.icon}</span>
                        <div>
                          <h4 className="font-bold text-xs uppercase tracking-wide text-[var(--ink)]">{block.name}</h4>
                          <span className="text-[10px] font-mono text-[#77899c]">{block.role}</span>
                        </div>
                      </div>
                      <span
                        className={`text-[9px] font-mono px-2 py-0.5 rounded-full font-bold uppercase ${
                          hasComponents
                            ? 'bg-emerald-100 text-emerald-800 border border-emerald-200'
                            : 'bg-rose-100 text-rose-800 border border-rose-200'
                        }`}
                      >
                        {hasComponents ? `${sub.components.length} Installed` : 'Missing'}
                      </span>
                    </div>

                    {/* Component Chips Inside Architecture Block */}
                    <div className="space-y-1.5 mt-3">
                      {hasComponents ? (
                        sub.components.map((c) => (
                          <div
                            key={c.id}
                            onMouseEnter={() => setHoveredNode(c.id)}
                            onMouseLeave={() => setHoveredNode(null)}
                            className={`p-2 rounded-xl bg-white/85 border text-xs flex items-center justify-between transition ${
                              hoveredNode === c.id
                                ? 'border-[var(--blue)] shadow-xs scale-[1.01]'
                                : 'border-white/80'
                            }`}
                          >
                            <div className="truncate mr-1">
                              <div className="font-bold text-[var(--ink)] text-[11px] truncate">{c.name}</div>
                              <div className="text-[9px] font-mono text-[#77899c] truncate">
                                {c.manufacturer} • {c.voltage}
                              </div>
                            </div>
                            <div className="flex items-center gap-1 shrink-0">
                              {c.power_mw > 0 && (
                                <span className="text-[9px] font-mono font-bold text-amber-700 bg-amber-50 px-1.5 py-0.5 rounded border border-amber-200">
                                  {c.power_mw}mW
                                </span>
                              )}
                              {onOpenDatasheet && (
                                <button
                                  type="button"
                                  onClick={(e) => {
                                    e.stopPropagation();
                                    const fullComp = components.find((item) => item.id === c.id) || (c as any);
                                    const url = fullComp.datasheet_url || fullComp.official_portal_url;
                                    if (url && !url.startsWith('/')) {
                                      window.open(url, '_blank', 'noopener,noreferrer');
                                    } else {
                                      onOpenDatasheet(fullComp);
                                    }
                                  }}
                                  className="text-[9px] font-mono text-emerald-700 hover:text-emerald-900 bg-emerald-50 px-1.5 py-0.5 rounded border border-emerald-200 hover:bg-emerald-100 cursor-pointer"
                                  title={`Open technical datasheet for ${c.name}`}
                                >
                                  📄
                                </button>
                              )}
                            </div>
                          </div>
                        ))
                      ) : (
                        <div className="text-[11px] font-mono text-rose-600 p-2 text-center bg-rose-50/50 rounded-lg border border-dashed border-rose-200">
                          Subsystem not installed in this configuration
                        </div>
                      )}
                    </div>
                  </div>

                  {/* Flow Summary Indicator */}
                  {hasComponents && (
                    <div className="mt-3 pt-2 border-t border-white/50 text-[10px] font-mono text-[#55677a] flex items-center justify-between">
                      <span>Interconnects:</span>
                      <span className="font-bold text-[var(--ink)]">
                        {diagram.edges.filter((e) => sub.components.some((c) => c.id === e.source || c.id === e.target)).length} routed buses
                      </span>
                    </div>
                  )}
                </div>
              );
            })}
          </div>

          {/* Graphical Signal Routing Flow Map */}
          <div className="p-4 rounded-2xl bg-white/60 border border-white/80 space-y-3">
            <div className="flex items-center justify-between text-xs">
              <span className="font-mono font-bold uppercase text-[var(--ink)] flex items-center gap-1.5">
                <span>🔄</span> Engineering Signal & Power Topology Map
              </span>
              <span className="text-[10px] font-mono text-[#77899c]">
                Arrowheads denote directed transmission direction (──▶)
              </span>
            </div>

            <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-2 max-h-56 overflow-y-auto pr-1">
              {filteredEdges.map((edge, idx) => {
                const isPower = edge.type === 'power';
                const isPwm = edge.type === 'control_pwm';
                const isData = ['data_i2c', 'data_uart', 'data_spi', 'gpio'].includes(edge.type);

                const badgeBg = isPower
                  ? 'bg-red-50 text-red-700 border-red-200'
                  : isPwm
                  ? 'bg-blue-50 text-blue-700 border-blue-200'
                  : isData
                  ? 'bg-emerald-50 text-emerald-700 border-emerald-200'
                  : 'bg-purple-50 text-purple-700 border-purple-200';

                const icon = isPower ? '⚡' : isPwm ? '🎛️' : isData ? '👁️' : '📡';

                return (
                  <div
                    key={idx}
                    className="p-2.5 rounded-xl bg-white border border-white/90 text-xs flex flex-col justify-between gap-1.5 shadow-2xs hover:shadow-sm transition"
                  >
                    <div className="flex items-center justify-between gap-1 text-[11px] font-mono">
                      <span className="font-bold text-[var(--ink)] truncate max-w-[45%]" title={edge.source}>
                        {edge.source}
                      </span>
                      <span className="text-[var(--blue)] font-bold text-xs">──▶</span>
                      <span className="font-bold text-[var(--blue)] truncate max-w-[45%]" title={edge.target}>
                        {edge.target}
                      </span>
                    </div>
                    <div className="flex items-center justify-between gap-1 pt-1 border-t border-gray-100">
                      <span className={`text-[9px] font-mono px-2 py-0.5 rounded-full border whitespace-nowrap flex items-center gap-1 ${badgeBg}`}>
                        <span>{icon}</span> {edge.label}
                      </span>
                      <span className="text-[9px] font-mono text-[#77899c] uppercase font-bold">{edge.type}</span>
                    </div>
                  </div>
                );
              })}
            </div>
          </div>
        </div>
      ) : (
        /* ── VIEW MODE 2: MODULAR SUBSYSTEM CARDS ──────────────────────────── */
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
          {subsystemList.map((sub) => {
            const isSelected = selectedSubsystem === sub.id;
            return (
              <div
                key={sub.id}
                onClick={() => setSelectedSubsystem(isSelected ? null : sub.id)}
                className={`p-4 rounded-xl border transition cursor-pointer space-y-3 ${
                  isSelected
                    ? 'bg-white/95 border-[var(--blue)] shadow-md shadow-blue-500/10'
                    : 'bg-white/50 border-white/60 hover:bg-white/70'
                }`}
              >
                <div className="flex items-center justify-between">
                  <div className="flex items-center gap-2">
                    <span className="text-xl">{sub.icon}</span>
                    <div>
                      <h4 className="font-bold text-sm text-[var(--ink)]">{sub.name}</h4>
                      <span className="text-[10px] font-mono text-[#77899c]">
                        {sub.components.length} component{sub.components.length > 1 ? 's' : ''}
                      </span>
                    </div>
                  </div>
                  <div
                    className="w-3 h-3 rounded-full"
                    style={{ backgroundColor: sub.color }}
                    title={sub.name}
                  />
                </div>

                {/* Component Chips Inside Subsystem */}
                <div className="space-y-1.5">
                  {sub.components.map((c) => (
                    <div
                      key={c.id}
                      className="p-2 rounded-lg bg-white/70 border border-white/80 text-xs flex items-center justify-between"
                    >
                      <div className="truncate mr-1">
                        <div className="font-bold text-[var(--ink)] truncate">{c.name}</div>
                        <div className="text-[10px] font-mono text-[#77899c] truncate">
                          {c.manufacturer} • {c.voltage || 'Standard logic'}
                        </div>
                      </div>
                      <div className="flex items-center gap-1.5 shrink-0">
                        {c.power_mw > 0 && (
                          <span className="text-[10px] font-mono text-amber-700 bg-amber-50 px-1.5 py-0.5 rounded">
                            {c.power_mw}mW
                          </span>
                        )}
                        {onOpenDatasheet && (
                          <button
                            type="button"
                            onClick={(e) => {
                              e.stopPropagation();
                              const fullComp = components.find((item) => item.id === c.id) || (c as any);
                              const url = fullComp.datasheet_url || fullComp.official_portal_url;
                              if (url && !url.startsWith('/')) {
                                window.open(url, '_blank', 'noopener,noreferrer');
                              } else {
                                onOpenDatasheet(fullComp);
                              }
                            }}
                            className="text-[10px] font-mono text-emerald-700 hover:text-emerald-900 bg-emerald-50 px-2 py-0.5 rounded border border-emerald-200 hover:bg-emerald-100 cursor-pointer"
                            title={`Open technical datasheet for ${c.name}`}
                          >
                            📄 Datasheet
                          </button>
                        )}
                      </div>
                    </div>
                  ))}
                </div>
              </div>
            );
          })}
        </div>
      )}

      {/* ── INCOMPATIBLE CONNECTIONS MODAL/ALERT IF PRESENT ─────────────── */}
      {diagram.incompatible_connections && diagram.incompatible_connections.length > 0 && (
        <div className="p-3.5 rounded-xl bg-rose-50/80 border border-rose-200 text-xs font-mono space-y-1">
          <div className="font-bold text-rose-800 flex items-center gap-1.5">
            <span>✕</span> Electrical / Bandwidth Interconnect Incompatibilities:
          </div>
          {diagram.incompatible_connections.map((c, i) => (
            <div key={i} className="text-rose-700 text-[11px] pl-3">
              • [{c.source} ──▶ {c.target}]: {c.message}
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
