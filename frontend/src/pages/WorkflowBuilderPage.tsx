import React, { useState } from 'react';
import { Network, Plus, Play, Sparkles, ArrowRight, ShieldCheck, Mail, Building, Calendar, CheckSquare } from 'lucide-react';
import { api } from '../services/api';

export const WorkflowBuilderPage: React.FC = () => {
  const [nodes, setNodes] = useState([
    { id: '1', title: 'Supervisor Intent Decomposer', type: 'supervisor', role: 'Planner', x: 50, y: 50 },
    { id: '2', title: 'Email Complaint Scanner', type: 'agent', role: 'Gmail Agent', x: 300, y: 50 },
    { id: '3', title: 'HubSpot CRM Enrichment', type: 'agent', role: 'CRM Agent', x: 550, y: 50 },
    { id: '4', title: 'Calendar Slot Finder', type: 'agent', role: 'Calendar Agent', x: 550, y: 160 },
    { id: '5', title: 'Human Approval Gate (HITL)', type: 'approval', role: 'Manager Gate', x: 800, y: 100 },
    { id: '6', title: 'Dispatch Outbound Communications', type: 'agent', role: 'Email Agent', x: 1050, y: 100 },
    { id: '7', title: 'Verification & Receipt Audit', type: 'verification', role: 'Audit Gatekeeper', x: 1300, y: 100 },
  ]);

  return (
    <div className="space-y-6 max-w-7xl mx-auto">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-xl font-bold text-white tracking-tight flex items-center gap-2">
            <Network className="w-5 h-5 text-cyan-400" /> Visual Workflow Builder
          </h1>
          <p className="text-xs text-slate-400 mt-1">
            Construct stateful LangGraph agent pipelines with human authorization gates.
          </p>
        </div>

        <div className="flex items-center gap-2">
          <button className="px-3.5 py-2 rounded-xl bg-slate-800 hover:bg-slate-700 text-xs text-slate-200 font-semibold border border-slate-700 transition-all flex items-center gap-1.5">
            <Plus className="w-3.5 h-3.5" /> Add Agent Node
          </button>
          <button className="px-4 py-2 rounded-xl bg-gradient-to-r from-cyan-500 to-blue-600 text-white text-xs font-semibold shadow-lg shadow-cyan-500/20 transition-all flex items-center gap-1.5">
            <Play className="w-3.5 h-3.5 fill-current" /> Test Execution
          </button>
        </div>
      </div>

      {/* Visual Canvas */}
      <div className="p-6 rounded-2xl bg-slate-950 border border-slate-800 relative overflow-x-auto min-h-[450px] flex items-center">
        <div className="flex items-center gap-6 min-w-max">
          {nodes.map((node, index) => (
            <React.Fragment key={node.id}>
              <div className={`w-56 p-4 rounded-xl border transition-all shadow-xl ${
                node.type === 'supervisor' ? 'bg-cyan-950/40 border-cyan-500/40 text-cyan-300' :
                node.type === 'approval' ? 'bg-amber-950/40 border-amber-500/40 text-amber-300 ring-2 ring-amber-500/20' :
                node.type === 'verification' ? 'bg-rose-950/40 border-rose-500/40 text-rose-300' :
                'bg-slate-900/90 border-slate-800 text-slate-200'
              }`}>
                <div className="flex items-center justify-between text-[10px] font-mono mb-2">
                  <span className="uppercase tracking-wider font-semibold">{node.type}</span>
                  <span className="text-slate-400">Step #{index + 1}</span>
                </div>
                <div className="text-xs font-bold leading-snug">{node.title}</div>
                <div className="text-[11px] text-slate-400 mt-1">{node.role}</div>

                {node.type === 'approval' && (
                  <div className="mt-2 text-[10px] px-2 py-0.5 rounded bg-amber-500/20 text-amber-300 font-semibold border border-amber-500/30 flex items-center gap-1">
                    <ShieldCheck className="w-3 h-3" /> State machine pauses
                  </div>
                )}
              </div>

              {index < nodes.length - 1 && (
                <div className="text-slate-600 flex items-center">
                  <ArrowRight className="w-5 h-5 text-slate-500" />
                </div>
              )}
            </React.Fragment>
          ))}
        </div>
      </div>
    </div>
  );
};
