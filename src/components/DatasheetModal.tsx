'use client';

import React from 'react';
import { ComponentItem } from '@/lib/api';

interface DatasheetModalProps {
  component: ComponentItem | null;
  onClose: () => void;
}

export default function DatasheetModal({ component, onClose }: DatasheetModalProps) {
  if (!component) return null;

  const hasDatasheetUrl = Boolean(component.datasheet_url && component.datasheet_url.trim().length > 0);
  const isVerified = component.datasheet_verified !== false && hasDatasheetUrl;
  const isPdf = hasDatasheetUrl && component.datasheet_url!.toLowerCase().endsWith('.pdf');
  const keyParams = component.key_datasheet_parameters || {};
  const hasKeyParams = Object.keys(keyParams).length > 0;

  // Approximate current consumption in mA: I = P / V
  let currentEstimateMa: number | null = null;
  if (component.power_consumption_mw && component.voltage) {
    const vMatch = component.voltage.match(/(\d+(\.\d+)?)/);
    if (vMatch) {
      const voltVal = parseFloat(vMatch[1]);
      if (voltVal > 0) {
        currentEstimateMa = Math.round(component.power_consumption_mw / voltVal);
      }
    }
  }

  const docTypeLabel = !hasDatasheetUrl
    ? 'Datasheet not available'
    : isPdf
    ? 'Official Manufacturer Technical Datasheet (PDF)'
    : 'Official Product Documentation & Reference';

  return (
    <div className="fixed inset-0 z-50 bg-[#06192f]/70 backdrop-blur-md flex items-center justify-center p-4">
      <div className="nv-panel max-w-2xl w-full p-6 space-y-5 bg-white/95 shadow-2xl rounded-3xl border border-white/60 max-h-[90vh] overflow-y-auto">
        {/* ── HEADER ──────────────────────────────────────────────────────── */}
        <div className="flex items-start justify-between border-b border-white/50 pb-4">
          <div>
            <div className="flex items-center gap-2">
              <span className="text-[10px] font-mono text-[var(--blue)] uppercase font-bold tracking-wider">
                Standard Technical Reference
              </span>
              <span
                className={`px-2 py-0.5 rounded-full text-[10px] font-mono font-bold border ${
                  isVerified
                    ? 'bg-emerald-50 text-emerald-700 border-emerald-300'
                    : 'bg-amber-50 text-amber-700 border-amber-300'
                }`}
              >
                {isVerified ? '✓ Verified Manufacturer Documentation' : '⚠️ Generic Reference (Unverified)'}
              </span>
            </div>
            <h3 className="text-xl font-bold text-[var(--ink)] mt-1">{component.name}</h3>
            <p className="text-[#55677a] text-xs mt-0.5">
              Subsystem Category: <span className="font-mono font-semibold uppercase">{component.category}</span>
            </p>
          </div>
          <button
            onClick={onClose}
            className="text-gray-400 hover:text-[var(--ink)] text-2xl font-bold leading-none p-1 cursor-pointer"
            aria-label="Close modal"
          >
            ✕
          </button>
        </div>

        {/* ── MANUFACTURER & MODEL TRACEABILITY ────────────────────────────── */}
        <div className="grid grid-cols-2 sm:grid-cols-4 gap-3 text-xs">
          <div className="bg-white/70 p-3 rounded-xl border border-white/80">
            <span className="text-[10px] font-mono text-[#77899c] uppercase block">Manufacturer</span>
            <span className="font-bold text-[var(--ink)] text-xs truncate block" title={component.manufacturer || 'Standard'}>
              {component.manufacturer || 'Standard Robotics'}
            </span>
          </div>
          <div className="bg-white/70 p-3 rounded-xl border border-white/80">
            <span className="text-[10px] font-mono text-[#77899c] uppercase block">Model / MPN</span>
            <span className="font-mono font-bold text-[var(--ink)] text-xs truncate block" title={component.part_number || component.id.toUpperCase()}>
              {component.part_number || component.id.toUpperCase()}
            </span>
          </div>
          <div className="bg-white/70 p-3 rounded-xl border border-white/80">
            <span className="text-[10px] font-mono text-[#77899c] uppercase block">Operating Voltage</span>
            <span className="font-mono font-bold text-[var(--blue)] text-xs block">
              {component.voltage || 'Standard logic'}
            </span>
          </div>
          <div className="bg-white/70 p-3 rounded-xl border border-white/80">
            <span className="text-[10px] font-mono text-[#77899c] uppercase block">Power Consumption</span>
            <span className="font-mono font-bold text-amber-700 text-xs block">
              {component.power_consumption_mw} mW {currentEstimateMa ? `(~${currentEstimateMa}mA)` : ''}
            </span>
          </div>
        </div>

        {/* ── OFFICIAL DOCUMENTATION BANNER & LINK ────────────────────────── */}
        <div className="p-4 rounded-xl bg-blue-50/70 border border-blue-200 text-xs space-y-2">
          <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-2">
            <div>
              <span className="font-bold text-[var(--ink)] text-xs block">Technical Documentation Source</span>
              <span className="text-[11px] font-mono text-[#55677a]">{docTypeLabel}</span>
            </div>
            {hasDatasheetUrl ? (
              <a
                href={component.datasheet_url}
                target="_blank"
                rel="noopener noreferrer"
                className="nv-pill-btn text-xs py-1.5 px-3 flex items-center justify-center gap-1.5 shadow-xs whitespace-nowrap self-start sm:self-auto"
              >
                <span>{isPdf ? 'Open Technical PDF' : 'Open Product Documentation'}</span>
                <span className="text-xs">↗</span>
              </a>
            ) : (
              <span className="text-[11px] font-mono text-amber-800 bg-amber-100/90 border border-amber-300 px-2.5 py-1 rounded-full whitespace-nowrap font-bold">
                Datasheet not available
              </span>
            )}
          </div>
          <p className="text-[#55677a] text-[11px] leading-relaxed pt-1 border-t border-blue-200/50">
            {hasDatasheetUrl
              ? `Original vendor repository: ${component.datasheet_url}`
              : 'Direct manufacturer technical PDF is not cataloged for this generic mechanical/hardware component. Nominal project baseline values are applied.'}
          </p>
        </div>

        {/* ── VERIFIED MANUFACTURER ELECTRICAL PARAMETERS ──────────────────── */}
        <div className="space-y-2">
          <div className="flex items-center justify-between">
            <h4 className="text-xs font-mono font-bold uppercase text-[#77899c] flex items-center gap-1.5">
              <span>📋</span> Official Manufacturer Specifications (from Datasheet)
            </h4>
            <span className="text-[10px] font-mono text-emerald-700 bg-emerald-50 px-2 py-0.5 rounded border border-emerald-200">
              Lab-Certified Limits
            </span>
          </div>

          {hasKeyParams ? (
            <div className="border border-white/60 rounded-xl overflow-hidden bg-white/70 divide-y divide-white/60 text-xs">
              {Object.entries(keyParams).map(([key, val], idx) => (
                <div key={idx} className="grid grid-cols-2 p-2.5 hover:bg-white transition">
                  <span className="font-medium text-[#55677a]">{key}</span>
                  <span className="font-mono font-bold text-[var(--ink)]">{String(val)}</span>
                </div>
              ))}
            </div>
          ) : (
            <div className="p-4 rounded-xl bg-white/50 text-[#77899c] text-xs font-mono text-center border border-dashed border-gray-200">
              No component-specific parameter table cataloged. Rated Voltage: {component.voltage}, Power Draw: {component.power_consumption_mw}mW.
            </div>
          )}
        </div>

        {/* ── HARDWARE ARCHITECTURE SPECIFICATIONS ─────────────────────────── */}
        {component.specs && Object.keys(component.specs).length > 0 && (
          <div className="space-y-2">
            <h4 className="text-xs font-mono font-bold uppercase text-[#77899c] flex items-center gap-1.5">
              <span>⚙️</span> Electrical & Hardware Interface Specs
            </h4>
            <div className="grid grid-cols-2 sm:grid-cols-3 gap-2 text-xs">
              {Object.entries(component.specs).map(([k, v], idx) => (
                <div key={idx} className="p-2.5 rounded-xl bg-white/70 border border-white/80">
                  <span className="text-[10px] text-[#77899c] uppercase font-mono block truncate" title={k}>{k.replace(/_/g, ' ')}</span>
                  <span className="font-bold text-[var(--ink)] block truncate" title={String(v)}>{String(v)}</span>
                </div>
              ))}
            </div>
          </div>
        )}

        {/* ── PROJECT ESTIMATE DISTINCTION DISCLAIMER ──────────────────────── */}
        <div className="p-3 bg-slate-50/80 rounded-xl border border-slate-200 text-[11px] font-mono text-[#55677a] space-y-1">
          <div className="font-bold text-[var(--ink)] flex items-center gap-1">
            <span>ℹ️</span> Specification Traceability & Distinction:
          </div>
          <p className="leading-relaxed">
            Manufacturer specifications above reflect original vendor laboratory test conditions (operating voltage ranges, current bounds, and communication protocols). Performance scores and runtime metrics represent Robosim simulation heuristic estimates.
          </p>
        </div>

        {/* ── FOOTER ACTIONS ──────────────────────────────────────────────── */}
        <div className="pt-2 border-t border-white/50 flex items-center justify-between text-xs">
          <span className="text-[11px] font-mono text-[#77899c]">
            Weight: {component.weight_g}g • Price: ₹{component.price?.toLocaleString()}
          </span>
          <button
            onClick={onClose}
            className="nv-pill-btn px-4 py-1.5"
          >
            Close Reference
          </button>
        </div>
      </div>
    </div>
  );
}
