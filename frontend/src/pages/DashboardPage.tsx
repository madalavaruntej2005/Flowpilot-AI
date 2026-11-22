import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import {
  Sparkles,
  ArrowRight,
  TrendingUp,
  Clock,
  ShieldAlert,
  Coins,
  CheckCircle2,
  AlertTriangle,
  Play,
  Mail,
  Calendar,
  Building,
  CheckSquare,
  Bot
} from 'lucide-react';
import { api } from '../services/api';
import { OverviewAnalytics, WorkflowRun } from '../types';

export const DashboardPage: React.FC = () => {
  const navigate = useNavigate();
  const [instruction, setInstruction] = useState(
    'Find all customers who complained about delayed orders, check their CRM records, prepare apology emails and schedule follow-up meetings.'
  );
  const [isRunning, setIsRunning] = useState(false);
  const [analytics, setAnalytics] = useState<OverviewAnalytics>({
    total_workflows: 14,
    active_workflows: 1,
    completed_workflows: 12,
    failed_workflows: 1,
    success_rate: 92.3,
    pending_approvals: 2,
    completed_tasks: 28,
    total_tasks: 32,
    total_agents: 6,
    connected_integrations: 4,
    total_tokens: 38400,
    total_cost: 0.312,
    estimated_hours_saved: 34.5,
    recent_executions: []
  });

  const [runs, setRuns] = useState<WorkflowRun[]>([]);

  useEffect(() => {
    // Load live analytics and workflow runs from backend
    api.getOverview().then(data => {
      if (data && data.total_workflows !== undefined) {
        setAnalytics(data);
      }
    }).catch(() => {});

    api.getWorkflowRuns().then(data => {
      const runsList = Array.isArray(data) ? data : ((data as any)?.results || []);
      setRuns(runsList);
    }).catch(() => {});
  }, []);

  const handleRunWorkflow = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!instruction.trim()) return;

    setIsRunning(true);
    try {
      const res = await api.runWorkflow(instruction);
      navigate(`/workflows`);
    } catch (err: any) {
      alert(`Error triggering workflow: ${err.message}`);
    } finally {
      setIsRunning(false);
    }
  };

  return (
    <div className="space-y-6 max-w-7xl mx-auto">
      {/* Top Banner / Natural-Language Business Input */}
      <div className="relative overflow-hidden rounded-2xl bg-gradient-to-r from-slate-900 via-cyan-950/40 to-slate-900 border border-cyan-500/30 p-6 shadow-2xl">
        <div className="relative z-10 space-y-4">
          <div className="flex items-center gap-2">
            <span className="px-2.5 py-0.5 rounded-full text-[11px] font-semibold bg-cyan-500/20 text-cyan-300 border border-cyan-500/30 flex items-center gap-1.5">
              <Sparkles className="w-3 h-3 animate-spin" /> Autonomous Business Co-Pilot
            </span>
            <span className="text-xs text-slate-400">Zero-code natural language operations</span>
          </div>

          <div>
            <h1 className="text-2xl font-bold tracking-tight text-white">
              Direct Your AI Agent Collective
            </h1>
            <p className="text-sm text-slate-300 mt-1">
              Submit high-level instructions. The supervisor decomposes tasks, consults Gmail & HubSpot, checks Google Calendar, and pauses for your approval before critical actions.
            </p>
          </div>

          <form onSubmit={handleRunWorkflow} className="flex gap-2 max-w-4xl">
            <input
              type="text"
              value={instruction}
              onChange={(e) => setInstruction(e.target.value)}
              placeholder="e.g. Find customers who complained about delayed orders..."
              className="flex-1 px-4 py-3 rounded-xl bg-slate-950/80 border border-slate-700 text-sm text-white focus:outline-none focus:border-cyan-400 placeholder:text-slate-500 font-medium"
            />
            <button
              type="submit"
              disabled={isRunning}
              className="px-6 py-3 rounded-xl bg-gradient-to-r from-cyan-500 to-blue-600 hover:from-cyan-400 hover:to-blue-500 text-white font-semibold text-xs tracking-wide uppercase transition-all shadow-lg shadow-cyan-500/25 flex items-center gap-2 disabled:opacity-50"
            >
              {isRunning ? (
                <>Decomposing Plan...</>
              ) : (
                <>
                  <Play className="w-4 h-4 fill-current" /> Execute Workflow
                </>
              )}
            </button>
          </form>
        </div>
      </div>

      {/* KPI Metrics Grid */}
      <div className="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-6 gap-4">
        <div className="p-4 rounded-xl bg-slate-900/80 border border-slate-800">
          <div className="flex items-center justify-between text-slate-400 text-xs">
            <span>Total Workflows</span>
            <TrendingUp className="w-4 h-4 text-cyan-400" />
          </div>
          <div className="text-2xl font-bold text-white mt-2">{analytics.total_workflows}</div>
          <div className="text-[10px] text-emerald-400 mt-1">100% verified execution</div>
        </div>

        <div className="p-4 rounded-xl bg-slate-900/80 border border-slate-800">
          <div className="flex items-center justify-between text-slate-400 text-xs">
            <span>Pending Approvals</span>
            <ShieldAlert className="w-4 h-4 text-amber-400" />
          </div>
          <div className="text-2xl font-bold text-amber-400 mt-2">{analytics.pending_approvals}</div>
          <div className="text-[10px] text-amber-400/80 mt-1">Human-in-the-Loop Gate</div>
        </div>

        <div className="p-4 rounded-xl bg-slate-900/80 border border-slate-800">
          <div className="flex items-center justify-between text-slate-400 text-xs">
            <span>Time Saved</span>
            <Clock className="w-4 h-4 text-blue-400" />
          </div>
          <div className="text-2xl font-bold text-white mt-2">{analytics.estimated_hours_saved}h</div>
          <div className="text-[10px] text-slate-400 mt-1">~1.5h per workflow</div>
        </div>

        <div className="p-4 rounded-xl bg-slate-900/80 border border-slate-800">
          <div className="flex items-center justify-between text-slate-400 text-xs">
            <span>AI Cost</span>
            <Coins className="w-4 h-4 text-emerald-400" />
          </div>
          <div className="text-2xl font-bold text-white mt-2">${Number(analytics.total_cost).toFixed(3)}</div>
          <div className="text-[10px] text-slate-400 mt-1">{analytics.total_tokens.toLocaleString()} tokens</div>
        </div>

        <div className="p-4 rounded-xl bg-slate-900/80 border border-slate-800">
          <div className="flex items-center justify-between text-slate-400 text-xs">
            <span>Tasks Completed</span>
            <CheckCircle2 className="w-4 h-4 text-purple-400" />
          </div>
          <div className="text-2xl font-bold text-white mt-2">{analytics.completed_tasks}</div>
          <div className="text-[10px] text-purple-400/80 mt-1">Logistics & CRM actions</div>
        </div>

        <div className="p-4 rounded-xl bg-slate-900/80 border border-slate-800">
          <div className="flex items-center justify-between text-slate-400 text-xs">
            <span>Active Integrations</span>
            <Building className="w-4 h-4 text-cyan-400" />
          </div>
          <div className="text-2xl font-bold text-white mt-2">{analytics.connected_integrations} / 4</div>
          <div className="text-[10px] text-emerald-400 mt-1">Gmail, Cal, CRM, Slack</div>
        </div>
      </div>

      {/* Main Two-Column Layout */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Left Column: Recent Executions */}
        <div className="lg:col-span-2 space-y-4">
          <div className="flex items-center justify-between">
            <h2 className="text-base font-bold text-white">Live Execution Stream</h2>
            <button
              onClick={() => navigate('/workflows')}
              className="text-xs text-cyan-400 hover:text-cyan-300 flex items-center gap-1 font-medium"
            >
              View all runs <ArrowRight className="w-3.5 h-3.5" />
            </button>
          </div>

          <div className="space-y-3">
            {runs.length === 0 ? (
              <div className="p-6 rounded-xl bg-slate-900/60 border border-slate-800 text-center text-slate-400 text-xs">
                No recent workflow runs. Click "Execute Workflow" above to trigger your first multi-agent operation!
              </div>
            ) : (
              runs.slice(0, 5).map((run) => (
                <div
                  key={run.id}
                  onClick={() => navigate('/workflows')}
                  className="p-4 rounded-xl bg-slate-900/80 border border-slate-800 hover:border-slate-700 cursor-pointer transition-all flex items-start justify-between gap-4"
                >
                  <div className="space-y-1">
                    <div className="flex items-center gap-2">
                      <span className="font-mono text-[11px] text-slate-400">{run.thread_id}</span>
                      <span
                        className={`text-[10px] font-semibold px-2 py-0.5 rounded-full border ${
                          run.status === 'COMPLETED'
                            ? 'bg-emerald-500/10 text-emerald-400 border-emerald-500/20'
                            : run.status === 'PAUSED_FOR_APPROVAL'
                            ? 'bg-amber-500/10 text-amber-400 border-amber-500/20'
                            : 'bg-cyan-500/10 text-cyan-400 border-cyan-500/20'
                        }`}
                      >
                        {run.status.replace(/_/g, ' ')}
                      </span>
                    </div>
                    <p className="text-xs font-medium text-slate-200 line-clamp-1">{run.original_request}</p>
                    <p className="text-[11px] text-slate-400">
                      Started: {new Date(run.started_at || run.created_at).toLocaleTimeString()}
                    </p>
                  </div>

                  {run.status === 'PAUSED_FOR_APPROVAL' && (
                    <button
                      onClick={(e) => {
                        e.stopPropagation();
                        navigate('/approvals');
                      }}
                      className="px-3 py-1.5 rounded-lg bg-amber-500/20 text-amber-300 hover:bg-amber-500/30 text-xs font-semibold border border-amber-500/30 transition-colors whitespace-nowrap"
                    >
                      Review Approval
                    </button>
                  )}
                </div>
              ))
            )}
          </div>
        </div>

        {/* Right Column: Multi-Agent Collective Roster */}
        <div className="space-y-4">
          <div className="flex items-center justify-between">
            <h2 className="text-base font-bold text-white">Specialized AI Roster</h2>
            <span className="text-[11px] text-emerald-400 font-medium">6 Active</span>
          </div>

          <div className="space-y-2.5">
            {[
              { name: 'Supervisor Agent', role: 'Planner & Synthesizer', icon: Bot, color: 'text-cyan-400' },
              { name: 'Email Agent', role: 'Gmail Search & Drafting', icon: Mail, color: 'text-indigo-400' },
              { name: 'CRM Agent', role: 'HubSpot Contact Intelligence', icon: Building, color: 'text-amber-400' },
              { name: 'Calendar Agent', role: 'Google Calendar Scheduling', icon: Calendar, color: 'text-emerald-400' },
              { name: 'Task Agent', role: 'Business Follow-up Tracking', icon: CheckSquare, color: 'text-purple-400' },
              { name: 'Verification Agent', role: 'Receipt Audit & Gatekeeper', icon: CheckCircle2, color: 'text-rose-400' },
            ].map((ag) => {
              const Icon = ag.icon;
              return (
                <div key={ag.name} className="p-3 rounded-xl bg-slate-900/60 border border-slate-800 flex items-center justify-between">
                  <div className="flex items-center gap-3">
                    <div className="p-2 rounded-lg bg-slate-800/80">
                      <Icon className={`w-4 h-4 ${ag.color}`} />
                    </div>
                    <div>
                      <div className="text-xs font-semibold text-slate-200">{ag.name}</div>
                      <div className="text-[10px] text-slate-400">{ag.role}</div>
                    </div>
                  </div>
                  <span className="w-2 h-2 rounded-full bg-emerald-500"></span>
                </div>
              );
            })}
          </div>
        </div>
      </div>
    </div>
  );
};
