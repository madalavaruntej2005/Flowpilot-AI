import React from 'react';
import { Settings, Building, ShieldCheck, Key, Cpu } from 'lucide-react';
import { useAppStore } from '../store/useStore';

export const SettingsPage: React.FC = () => {
  const { user, activeOrg } = useAppStore();

  return (
    <div className="space-y-6 max-w-4xl mx-auto">
      <div>
        <h1 className="text-xl font-bold text-white tracking-tight flex items-center gap-2">
          <Settings className="w-5 h-5 text-cyan-400" /> Platform & Organization Settings
        </h1>
        <p className="text-xs text-slate-400 mt-1">
          Configure organization security policies, OpenAI models, and team roles.
        </p>
      </div>

      <div className="p-6 rounded-2xl bg-slate-900/80 border border-slate-800 space-y-6">
        <div className="space-y-3">
          <h3 className="text-sm font-bold text-white flex items-center gap-2">
            <Building className="w-4 h-4 text-cyan-400" /> Organization Profile
          </h3>
          <div className="grid grid-cols-2 gap-4 text-xs">
            <div>
              <label className="text-slate-400">Organization Name</label>
              <input disabled value={activeOrg} className="w-full mt-1 p-2.5 rounded-xl bg-slate-950 border border-slate-700 text-slate-200" />
            </div>
            <div>
              <label className="text-slate-400">Domain Scoping</label>
              <input disabled value="acmeglobal.com" className="w-full mt-1 p-2.5 rounded-xl bg-slate-950 border border-slate-700 text-slate-200" />
            </div>
          </div>
        </div>

        <div className="space-y-3 pt-4 border-t border-slate-800">
          <h3 className="text-sm font-bold text-white flex items-center gap-2">
            <Cpu className="w-4 h-4 text-emerald-400" /> AI Model Parameters
          </h3>
          <div className="grid grid-cols-2 gap-4 text-xs">
            <div>
              <label className="text-slate-400">Default Model</label>
              <input disabled value="gpt-4o" className="w-full mt-1 p-2.5 rounded-xl bg-slate-950 border border-slate-700 text-slate-200 font-mono" />
            </div>
            <div>
              <label className="text-slate-400">Temperature</label>
              <input disabled value="0.1 (Strict deterministic outputs)" className="w-full mt-1 p-2.5 rounded-xl bg-slate-950 border border-slate-700 text-slate-200" />
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};
