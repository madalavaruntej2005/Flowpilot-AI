import React, { useState, useEffect } from 'react';
import { GitBranch, Play, Clock, CheckCircle2, AlertTriangle, ShieldAlert, ArrowRight, FileText } from 'lucide-react';
import { api } from '../services/api';
import { WorkflowRun } from '../types';

export const WorkflowsPage: React.FC = () => {
  const [runs, setRuns] = useState<WorkflowRun[]>([]);
  const [selectedRun, setSelectedRun] = useState<WorkflowRun | null>(null);

  const loadRuns = () => {
    api.getWorkflowRuns().then(data => {
      const runsList = Array.isArray(data) ? data : ((data as any)?.results || []);
      setRuns(runsList);
      if (runsList.length > 0 && !selectedRun) {
        setSelectedRun(runsList[0]);
      }
    }).catch(() => {});
  };

  useEffect(() => {
    loadRuns();
  }, []);

  return (
    <div className="space-y-6 max-w-7xl mx-auto">
      <div>
        <h1 className="text-xl font-bold text-white tracking-tight flex items-center gap-2">
          <GitBranch className="w-5 h-5 text-cyan-400" /> Workflows & Execution Timeline
        </h1>
        <p className="text-xs text-slate-400 mt-1">
          Monitor multi-agent execution steps, task results, and verified external action receipts.
        </p>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Left Column: Runs List */}
        <div className="space-y-3">
          <div className="text-xs font-bold text-slate-400 uppercase tracking-wider">Execution History</div>
          {runs.map((r) => (
            <div
              key={r.id}
              onClick={() => setSelectedRun(r)}
              className={`p-4 rounded-xl border cursor-pointer transition-all ${
                selectedRun?.id === r.id
                  ? 'bg-cyan-500/10 border-cyan-500/40 shadow-lg'
                  : 'bg-slate-900/60 border-slate-800 hover:border-slate-700'
              }`}
            >
              <div className="flex items-center justify-between mb-1.5">
                <span className="font-mono text-[11px] text-slate-400">{r.thread_id}</span>
                <span className={`text-[10px] font-semibold px-2 py-0.5 rounded-full border ${
                  r.status === 'COMPLETED' ? 'bg-emerald-500/10 text-emerald-400 border-emerald-500/30' :
                  r.status === 'PAUSED_FOR_APPROVAL' ? 'bg-amber-500/10 text-amber-300 border-amber-500/30' :
                  'bg-cyan-500/10 text-cyan-400 border-cyan-500/30'
                }`}>
                  {r.status}
                </span>
              </div>
              <p className="text-xs text-slate-200 line-clamp-2">{r.original_request}</p>
              <div className="text-[10px] text-slate-400 mt-2 flex items-center justify-between">
                <span>{new Date(r.created_at).toLocaleString()}</span>
                <span>{r.tasks?.length || 0} subtasks</span>
              </div>
            </div>
          ))}
        </div>

        {/* Right Column: Detailed Execution Timeline */}
        <div className="lg:col-span-2 space-y-4">
          {selectedRun ? (
            <div className="p-6 rounded-2xl bg-slate-900/80 border border-slate-800 space-y-6">
              {/* Header */}
              <div className="space-y-2 border-b border-slate-800 pb-4">
                <div className="flex items-center justify-between">
                  <span className="font-mono text-xs text-cyan-400 font-semibold">{selectedRun.thread_id}</span>
                  <span className="text-xs text-slate-400">Duration: ~3.2s</span>
                </div>
                <h3 className="text-base font-bold text-white">{selectedRun.original_request}</h3>
              </div>

              {/* Subtask Steps */}
              <div className="space-y-3">
                <h4 className="text-xs font-bold text-slate-300 uppercase tracking-wider">Subtask Decomposition</h4>
                {selectedRun.tasks?.map((task, idx) => (
                  <div key={task.id || idx} className="p-3.5 rounded-xl bg-slate-950/70 border border-slate-800 flex items-start justify-between gap-4">
                    <div className="flex items-start gap-3">
                      <div className="p-1.5 rounded bg-emerald-500/10 border border-emerald-500/30 text-emerald-400 mt-0.5">
                        <CheckCircle2 className="w-4 h-4" />
                      </div>
                      <div>
                        <div className="text-xs font-semibold text-white">{task.task_name}</div>
                        <div className="text-[11px] text-slate-400 font-mono mt-0.5">Assigned Agent: {task.agent_name || 'Multi-Agent Worker'}</div>
                      </div>
                    </div>
                    <span className="px-2 py-0.5 rounded text-[10px] font-mono bg-slate-800 text-slate-300">
                      {task.status}
                    </span>
                  </div>
                ))}
              </div>

              {/* Executive Final Report */}
              {selectedRun.execution_report && (
                <div className="space-y-2 pt-4 border-t border-slate-800">
                  <h4 className="text-xs font-bold text-slate-300 uppercase tracking-wider flex items-center gap-1.5">
                    <FileText className="w-4 h-4 text-cyan-400" /> Synthesized Executive Report
                  </h4>
                  <div className="p-4 rounded-xl bg-slate-950 border border-slate-800 text-xs text-slate-300 whitespace-pre-wrap font-sans leading-relaxed">
                    {selectedRun.execution_report}
                  </div>
                </div>
              )}
            </div>
          ) : (
            <div className="p-8 rounded-2xl bg-slate-900/60 border border-slate-800 text-center text-slate-400 text-xs">
              Select a workflow run on the left to view the execution timeline.
            </div>
          )}
        </div>
      </div>
    </div>
  );
};
