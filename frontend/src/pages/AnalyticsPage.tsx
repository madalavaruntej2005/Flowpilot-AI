import React from 'react';
import { BarChart3, TrendingUp, Clock, Coins, CheckCircle2 } from 'lucide-react';
import { ResponsiveContainer, AreaChart, Area, XAxis, YAxis, Tooltip, CartesianGrid, BarChart, Bar } from 'recharts';

const dailyWorkflowData = [
  { date: 'Mon', completed: 8, failed: 0 },
  { date: 'Tue', completed: 11, failed: 1 },
  { date: 'Wed', completed: 14, failed: 0 },
  { date: 'Thu', completed: 12, failed: 1 },
  { date: 'Fri', completed: 18, failed: 0 },
  { date: 'Sat', completed: 9, failed: 0 },
  { date: 'Sun', completed: 15, failed: 0 },
];

const agentTokenData = [
  { name: 'Supervisor', tokens: 12400 },
  { name: 'Email Agent', tokens: 18200 },
  { name: 'CRM Agent', tokens: 8900 },
  { name: 'Calendar', tokens: 6400 },
  { name: 'Task Agent', tokens: 4200 },
  { name: 'Verification', tokens: 5300 },
];

export const AnalyticsPage: React.FC = () => {
  return (
    <div className="space-y-6 max-w-7xl mx-auto">
      <div>
        <h1 className="text-xl font-bold text-white tracking-tight flex items-center gap-2">
          <BarChart3 className="w-5 h-5 text-cyan-400" /> Performance & AI Usage Analytics
        </h1>
        <p className="text-xs text-slate-400 mt-1">
          Real-time metrics on workflow throughput, token consumption, and business hours saved.
        </p>
      </div>

      {/* KPI Cards */}
      <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
        <div className="p-4 rounded-xl bg-slate-900/80 border border-slate-800">
          <div className="text-slate-400 text-xs">Total Operations</div>
          <div className="text-2xl font-bold text-white mt-1">87</div>
          <div className="text-[10px] text-emerald-400 mt-0.5">97.7% Success Rate</div>
        </div>
        <div className="p-4 rounded-xl bg-slate-900/80 border border-slate-800">
          <div className="text-slate-400 text-xs">Business Hours Saved</div>
          <div className="text-2xl font-bold text-blue-400 mt-1">130.5 hrs</div>
          <div className="text-[10px] text-slate-400 mt-0.5">~$6,500 labor value</div>
        </div>
        <div className="p-4 rounded-xl bg-slate-900/80 border border-slate-800">
          <div className="text-slate-400 text-xs">AI Spend (MTD)</div>
          <div className="text-2xl font-bold text-emerald-400 mt-1">$4.18</div>
          <div className="text-[10px] text-slate-400 mt-0.5">GPT-4o Structured</div>
        </div>
        <div className="p-4 rounded-xl bg-slate-900/80 border border-slate-800">
          <div className="text-slate-400 text-xs">Human Interventions</div>
          <div className="text-2xl font-bold text-amber-400 mt-1">100%</div>
          <div className="text-[10px] text-amber-400/80 mt-0.5">Zero unvetted write actions</div>
        </div>
      </div>

      {/* Charts Grid */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Daily Execution Volume */}
        <div className="p-5 rounded-2xl bg-slate-900/80 border border-slate-800 space-y-4">
          <h3 className="text-sm font-bold text-white">Weekly Workflow Executions</h3>
          <div className="h-64">
            <ResponsiveContainer width="100%" height="100%">
              <AreaChart data={dailyWorkflowData}>
                <defs>
                  <linearGradient id="colorComp" x1="0" y1="0" x2="0" y2="1">
                    <stop offset="5%" stopColor="#06b6d4" stopOpacity={0.4}/>
                    <stop offset="95%" stopColor="#06b6d4" stopOpacity={0}/>
                  </linearGradient>
                </defs>
                <CartesianGrid strokeDasharray="3 3" stroke="#1e293b" />
                <XAxis dataKey="date" stroke="#64748b" fontSize={11} />
                <YAxis stroke="#64748b" fontSize={11} />
                <Tooltip contentStyle={{ backgroundColor: '#0f172a', borderColor: '#334155', fontSize: '11px' }} />
                <Area type="monotone" dataKey="completed" stroke="#06b6d4" fillOpacity={1} fill="url(#colorComp)" />
              </AreaChart>
            </ResponsiveContainer>
          </div>
        </div>

        {/* Token Consumption by Agent */}
        <div className="p-5 rounded-2xl bg-slate-900/80 border border-slate-800 space-y-4">
          <h3 className="text-sm font-bold text-white">AI Token Usage by Agent</h3>
          <div className="h-64">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={agentTokenData}>
                <CartesianGrid strokeDasharray="3 3" stroke="#1e293b" />
                <XAxis dataKey="name" stroke="#64748b" fontSize={10} />
                <YAxis stroke="#64748b" fontSize={11} />
                <Tooltip contentStyle={{ backgroundColor: '#0f172a', borderColor: '#334155', fontSize: '11px' }} />
                <Bar dataKey="tokens" fill="#6366f1" radius={[4, 4, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>
      </div>
    </div>
  );
};
