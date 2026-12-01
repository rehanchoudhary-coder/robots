'use client';

import React, { useState } from 'react';
import { ValidationReport } from '@/lib/api';

interface ValidationPanelProps {
  title?: string;
  report?: ValidationReport | null;
  subtitle?: string;
}

export default function ValidationPanel({
  title = 'System Validation Report',
  report,
  subtitle = 'Automated physical, electrical, and constraint verification.'
}: ValidationPanelProps) {
  const [expanded, setExpanded] = useState<boolean>(true);

  if (!report) {
    return (
      <div className="nv-panel-solid p-6 text-center text-[#77899c] font-mono text-xs border border-dashed border-white/50 rounded-2xl">
        No validation report available. Run component configuration or simulation to generate.
      </div>
    );
  }

  const isPassed = report.status === 'PASSED';
  const isWarning = report.status === 'WARNING';
  const isFailed = report.status === 'FAILED';

  const badgeStyle = isPassed
    ? 'bg-emerald-500/15 border-emerald-500/30 text-emerald-700'
    : isWarning
    ? 'bg-amber-500/15 border-amber-500/30 text-amber-700'
    : 'bg-rose-500/15 border-rose-500/30 text-rose-700';

  const statusIcon = isPassed ? '✓' : isWarning ? '⚠️' : '✕';

  return (
    <div className="nv-panel-solid p-6 space-y-4 rounded-2xl border border-white/50">
      {/* Header with Title and Overall Status */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3 pb-3 border-b border-white/40">
        <div>
          <div className="flex items-center gap-2">
            <span className="text-[10px] font-mono font-bold uppercase tracking-wider text-[var(--blue)]">
              Validation Engine
            </span>
            <span className={`px-2.5 py-0.5 text-[11px] font-bold font-mono rounded-full border flex items-center gap-1 ${badgeStyle}`}>
              <span>{statusIcon}</span> {report.status}
            </span>
          </div>
          <h3 className="text-lg font-bold text-[var(--ink)] mt-1">{title}</h3>
          <p className="text-[#55677a] text-xs mt-0.5">{subtitle}</p>
        </div>

        <button
          onClick={() => setExpanded(!expanded)}
          className="text-xs font-mono font-medium text-[var(--blue)] hover:underline self-start sm:self-auto"
        >
          {expanded ? 'Collapse Details ▴' : `View All Checks (${report.total_checks}) ▾`}
        </button>
      </div>

      {/* Summary Counters */}
      <div className="grid grid-cols-2 sm:grid-cols-4 gap-3">
        <div className="bg-white/60 p-3 rounded-xl border border-white/60">
          <div className="text-[10px] font-mono uppercase text-[#77899c]">Total Checks</div>
          <div className="text-xl font-extrabold text-[var(--ink)] font-mono">{report.total_checks}</div>
        </div>
        <div className="bg-emerald-50/70 p-3 rounded-xl border border-emerald-200/50">
          <div className="text-[10px] font-mono uppercase text-emerald-700">Passed</div>
          <div className="text-xl font-extrabold text-emerald-600 font-mono">{report.passed_checks}</div>
        </div>
        <div className="bg-amber-50/70 p-3 rounded-xl border border-amber-200/50">
          <div className="text-[10px] font-mono uppercase text-amber-700">Warnings</div>
          <div className="text-xl font-extrabold text-amber-600 font-mono">{report.warning_checks}</div>
        </div>
        <div className="bg-rose-50/70 p-3 rounded-xl border border-rose-200/50">
          <div className="text-[10px] font-mono uppercase text-rose-700">Failed</div>
          <div className="text-xl font-extrabold text-rose-600 font-mono">{report.failed_checks}</div>
        </div>
      </div>

      {/* Summary Message Banner */}
      <div className={`p-3.5 rounded-xl border text-xs leading-relaxed font-medium ${badgeStyle}`}>
        {report.summary}
      </div>

      {/* Identified Issues & Parameter Anomalies */}
      {expanded && ((report.errors && report.errors.length > 0) || (report.warnings && report.warnings.length > 0)) && (
        <div className="space-y-2 pt-1">
          {report.errors && report.errors.length > 0 && (
            <div className="p-3 bg-rose-50/80 border border-rose-200/60 rounded-xl space-y-1">
              <div className="text-[10px] font-mono font-bold uppercase text-rose-700 flex items-center gap-1">
                <span>✕</span> Critical Anomalies & Missing Values ({report.errors.length})
              </div>
              <ul className="text-xs text-rose-800 space-y-1 pl-4 list-disc">
                {report.errors.map((err, i) => (
                  <li key={i} className="leading-relaxed font-mono text-[11px]">{err}</li>
                ))}
              </ul>
            </div>
          )}

          {report.warnings && report.warnings.length > 0 && (
            <div className="p-3 bg-amber-50/80 border border-amber-200/60 rounded-xl space-y-1">
              <div className="text-[10px] font-mono font-bold uppercase text-amber-700 flex items-center gap-1">
                <span>⚠️</span> Operational & Compatibility Warnings ({report.warnings.length})
              </div>
              <ul className="text-xs text-amber-800 space-y-1 pl-4 list-disc">
                {report.warnings.map((warn, i) => (
                  <li key={i} className="leading-relaxed font-mono text-[11px]">{warn}</li>
                ))}
              </ul>
            </div>
          )}
        </div>
      )}

      {/* Check Items List */}
      {expanded && report.checks && report.checks.length > 0 && (
        <div className="space-y-2 pt-2">
          <h4 className="text-xs font-mono font-bold uppercase text-[#77899c]">Verification Details</h4>
          <div className="space-y-2">
            {report.checks.map((check, idx) => {
              const checkPass = check.passed;
              const checkWarn = !checkPass && check.severity === 'WARNING';
              const checkFail = !checkPass && check.severity === 'ERROR';

              const rowBg = checkPass
                ? 'bg-white/50 border-white/60'
                : checkWarn
                ? 'bg-amber-500/10 border-amber-500/30'
                : 'bg-rose-500/10 border-rose-500/30';

              const icon = checkPass ? '✓' : checkWarn ? '⚠️' : '✕';
              const iconColor = checkPass ? 'text-emerald-600' : checkWarn ? 'text-amber-600' : 'text-rose-600';

              return (
                <div key={idx} className={`p-3 rounded-xl border text-xs flex items-start gap-3 transition ${rowBg}`}>
                  <span className={`font-bold text-sm ${iconColor} mt-0.5`}>{icon}</span>
                  <div className="flex-1">
                    <div className="flex items-center justify-between gap-2">
                      <span className="font-bold text-[var(--ink)]">{check.name}</span>
                      <span className={`text-[10px] font-mono px-2 py-0.5 rounded-full uppercase font-bold ${
                        checkPass ? 'bg-emerald-100 text-emerald-700' : checkWarn ? 'bg-amber-100 text-amber-800' : 'bg-rose-100 text-rose-800'
                      }`}>
                        {checkPass ? 'PASSED' : check.severity}
                      </span>
                    </div>
                    <p className="text-[#55677a] mt-1 text-[11px] leading-relaxed">{check.message}</p>
                  </div>
                </div>
              );
            })}
          </div>
        </div>
      )}
    </div>
  );
}
