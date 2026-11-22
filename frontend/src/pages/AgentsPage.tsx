import React, { useState, useEffect } from 'react';
import { Bot, Mail, Building, Calendar, CheckSquare, CheckCircle2, ShieldAlert, Cpu, Sliders } from 'lucide-react';
import { api } from '../services/api';
import { Agent } from '../types';

export const AgentsPage: React.FC = () => {
  const [agents, setAgents] = useState<Agent[]>([]);

  useEffect(() => {
    api.getAgents().then(data => {
      const list = Array.isArray(data) ? data : ((data as any)?.results || []);
      setAgents(list);
    }).catch(() => {});
  }, []);

  return (
    <div className="space-y-6 max-w-7xl mx-auto">
      <div>
        <h1 className="text-xl font-bold text-white tracking-tight">Multi-Agent Collective</h1>
        <p className="text-xs text-slate-400 mt-1">
          Configured specialized agents collaborating under the LangGraph Supervisor.
        </p>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
        {agents.map((agent) => (
          <div key={agent.id} className="p-5 rounded-2xl bg-slate-900/80 border border-slate-800 flex flex-col justify-between space-y-4">
            <div className="space-y-3">
              <div className="flex items-center justify-between">
                <div className="flex items-center gap-2.5">
                  <div className="p-2.5 rounded-xl bg-cyan-500/10 border border-cyan-500/20 text-cyan-400">
                    <Bot className="w-5 h-5" />
                  </div>
                  <div>
                    <h3 className="text-sm font-bold text-white">{agent.name}</h3>
                    <span className="text-[10px] text-slate-400 font-mono uppercase">{agent.agent_type}</span>
                  </div>
                </div>
                <span className={`px-2 py-0.5 rounded-full text-[10px] font-semibold border ${
                  agent.is_active ? 'bg-emerald-500/10 text-emerald-400 border-emerald-500/30' : 'bg-slate-700 text-slate-400 border-slate-600'
                }`}>
                  {agent.is_active ? 'Active' : 'Disabled'}
                </span>
              </div>

              <p className="text-xs text-slate-300 leading-relaxed">{agent.description}</p>

              {/* Tools List */}
              <div className="space-y-1.5 pt-2 border-t border-slate-800">
                <span className="text-[10px] font-semibold text-slate-400 uppercase tracking-wider">Assigned Tools ({agent.tools?.length || 0})</span>
                <div className="flex flex-wrap gap-1.5">
                  {agent.tools?.map((tool) => (
                    <span
                      key={tool.id}
                      className={`px-2 py-0.5 rounded text-[10px] font-mono border ${
                        tool.requires_approval
                          ? 'bg-amber-500/10 text-amber-300 border-amber-500/30'
                          : 'bg-slate-800 text-slate-300 border-slate-700'
                      }`}
                    >
                      {tool.name} {tool.requires_approval ? '🔒' : ''}
                    </span>
                  ))}
                </div>
              </div>
            </div>

            {/* Footer with model info */}
            <div className="pt-3 border-t border-slate-800/80 flex items-center justify-between text-[11px] text-slate-400">
              <div className="flex items-center gap-1.5 font-mono">
                <Cpu className="w-3.5 h-3.5 text-cyan-400" />
                <span>{agent.model_name || 'gpt-4o'}</span>
              </div>
              <div>{agent.execution_count || 12} runs</div>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
};
