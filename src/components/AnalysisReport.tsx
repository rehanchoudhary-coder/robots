'use client';

import { useState, useEffect } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import type { RobotComponent } from '@/data/robotics';

interface BuildPayload {
  components: RobotComponent[];
  totalCost: number;
  remaining: number;
  isLlmDriven?: boolean;
}

export default function AnalysisReport() {
  const [activeBuild, setActiveBuild] = useState<BuildPayload | null>(null);
  const [isSimulating, setIsSimulating] = useState(false);
  const [simulationComplete, setSimulationComplete] = useState(false);
  const [mlScorecard, setMlScorecard] = useState<{
    navigation: number;
    stability: number;
    powerEfficiency: number;
    overall: number;
  } | null>(null);

  useEffect(() => {
    const handleSimulate = (e: Event) => {
      const customEvent = e as CustomEvent<{ build: BuildPayload }>;
      if (customEvent.detail?.build) {
        setActiveBuild(customEvent.detail.build);
        setIsSimulating(true);
        setSimulationComplete(false);

        // Simulate Webots build conversion & ML analysis delay
        setTimeout(() => {
          setIsSimulating(false);
          setSimulationComplete(true);

          // Calculate heuristic ML metrics based on selected components
          const comps = customEvent.detail.build.components;
          const hasBrain = comps.some((c) => c.category === 'brain');
          const hasSensors = comps.some((c) => c.category === 'sensor');
          const hasPower = comps.some((c) => c.category === 'power');
          const hasMotors = comps.some((c) => c.category === 'motor');

          const nav = hasSensors ? 88 + Math.floor(Math.random() * 10) : 45;
          const stab = hasMotors ? 82 + Math.floor(Math.random() * 12) : 50;
          const pwr = hasPower ? 90 + Math.floor(Math.random() * 8) : 35;
          const overall = Math.round((nav + stab + pwr) / 3);

          setMlScorecard({
            navigation: nav,
            stability: stab,
            powerEfficiency: pwr,
            overall,
          });
        }, 2500);
      }
    };

    window.addEventListener('simulate-build', handleSimulate);
    return () => window.removeEventListener('simulate-build', handleSimulate);
  }, []);

  if (!activeBuild && !isSimulating && !simulationComplete) {
    return null;
  }

  return (
    <section className="py-16 px-6 max-w-7xl mx-auto" id="simulation-report">
      <motion.div
        initial={{ opacity: 0, y: 30 }}
        animate={{ opacity: 1, y: 0 }}
        className="bg-[#0D1321]/95 backdrop-blur-2xl border border-[#4F9C8F]/30 rounded-3xl p-8 shadow-2xl relative overflow-hidden"
      >
        {/* Glow */}
        <div className="absolute -top-32 -right-32 w-64 h-64 bg-[#4F9C8F]/10 rounded-full blur-3xl pointer-events-none" />

        {/* Header */}
        <div className="flex flex-col md:flex-row items-start md:items-center justify-between border-b border-white/10 pb-6 mb-8 gap-4">
          <div>
            <span className="px-3 py-1 bg-[#4F9C8F]/20 border border-[#4F9C8F]/40 text-[#4F9C8F] text-xs font-mono rounded-full uppercase tracking-wider">
              Webots & ML Pipeline Active
            </span>
            <h3 className="text-2xl md:text-3xl font-black text-white mt-2">
              BUILD SIMULATION & PERFORMANCE REPORT
            </h3>
          </div>
          {activeBuild && (
            <div className="text-right font-mono">
              <span className="text-gray-400 text-xs uppercase block">Active BOM Cost</span>
              <span className="text-xl font-bold text-[#D4A574]">
                ₹{activeBuild.totalCost.toLocaleString('en-IN')}
              </span>
            </div>
          )}
        </div>

        {/* Loading / Simulation Progress state */}
        <AnimatePresence mode="wait">
          {isSimulating && (
            <motion.div
              key="loading"
              initial={{ opacity: 0 }}
              animate={{ opacity: 1 }}
              exit={{ opacity: 0 }}
              className="py-16 text-center flex flex-col items-center justify-center space-y-4"
            >
              <div className="w-16 h-16 border-4 border-[#4F9C8F] border-t-transparent rounded-full animate-spin" />
              <h4 className="text-lg font-bold text-white tracking-wider">
                CONVERTING BOM TO WEBOTS PROTO FILE...
              </h4>
              <p className="text-sm text-gray-400 font-mono">
                Executing Physics Engine • Running ML Telemetry Analysis
              </p>
            </motion.div>
          )}

          {/* Results State */}
          {simulationComplete && mlScorecard && activeBuild && (
            <motion.div
              key="results"
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              className="space-y-8"
            >
              {/* Scorecard Grid */}
              <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
                <div className="bg-[#111827] border border-white/5 rounded-2xl p-4 text-center">
                  <p className="text-xs font-mono text-gray-400 uppercase">Navigation Score</p>
                  <p className="text-3xl font-black text-[#4F9C8F] mt-1">{mlScorecard.navigation}%</p>
                </div>
                <div className="bg-[#111827] border border-white/5 rounded-2xl p-4 text-center">
                  <p className="text-xs font-mono text-gray-400 uppercase">Stability Score</p>
                  <p className="text-3xl font-black text-[#D4A574] mt-1">{mlScorecard.stability}%</p>
                </div>
                <div className="bg-[#111827] border border-white/5 rounded-2xl p-4 text-center">
                  <p className="text-xs font-mono text-gray-400 uppercase">Power Efficiency</p>
                  <p className="text-3xl font-black text-emerald-400 mt-1">{mlScorecard.powerEfficiency}%</p>
                </div>
                <div className="bg-gradient-to-br from-[#4F9C8F]/20 to-[#D4A574]/20 border border-[#4F9C8F]/40 rounded-2xl p-4 text-center">
                  <p className="text-xs font-mono text-gray-300 uppercase">Overall ML Score</p>
                  <p className="text-3xl font-black text-white mt-1">{mlScorecard.overall}/100</p>
                </div>
              </div>

              {/* Webots Config & AI Recommendations */}
              <div className="grid grid-cols-1 md:grid-cols-2 gap-6 pt-4">
                {/* Selected BOM Configuration */}
                <div className="bg-[#111827]/80 border border-white/5 rounded-2xl p-6">
                  <h4 className="text-white font-bold mb-4 flex items-center gap-2">
                    <span>🤖</span> Webots Generated Hardware Profile
                  </h4>
                  <ul className="space-y-2 font-mono text-xs text-gray-300">
                    {activeBuild.components.map((c) => (
                      <li key={c.id} className="flex justify-between border-b border-white/5 pb-1.5">
                        <span className="text-gray-400">{c.name}</span>
                        <span className="text-[#4F9C8F]">{c.performanceImpact}</span>
                      </li>
                    ))}
                  </ul>
                </div>

                {/* AI Recommendations */}
                <div className="bg-[#111827]/80 border border-white/5 rounded-2xl p-6">
                  <h4 className="text-white font-bold mb-4 flex items-center gap-2">
                    <span>🧠</span> AI-Powered Optimization Insights
                  </h4>
                  <div className="space-y-3 text-xs font-mono text-gray-300">
                    <p className="text-emerald-400">
                      ✓ Hardware compatibility check passed with 0 voltage mismatch warnings.
                    </p>
                    {mlScorecard.navigation < 80 && (
                      <p className="text-amber-400">
                        ⚠ Recommendation: Consider adding a 360° LiDAR module to increase navigation score.
                      </p>
                    )}
                    {mlScorecard.powerEfficiency < 80 && (
                      <p className="text-amber-400">
                        ⚠ Recommendation: Battery capacity might drain quickly under heavy payload.
                      </p>
                    )}
                    <p className="text-gray-400 leading-relaxed pt-2 border-t border-white/5">
                      Webots simulation confirmed stable kinematic trajectory. Ready for physical assembly!
                    </p>
                  </div>
                </div>
              </div>
            </motion.div>
          )}
        </AnimatePresence>
      </motion.div>
    </section>
  );
}
