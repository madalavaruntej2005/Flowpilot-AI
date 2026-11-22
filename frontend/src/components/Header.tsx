import React from 'react';
import { Building2, Bell, ShieldCheck, User } from 'lucide-react';
import { useAppStore } from '../store/useStore';

export const Header: React.FC = () => {
  const { user, activeOrg } = useAppStore();

  return (
    <header className="h-16 border-b border-slate-800 bg-slate-900/40 backdrop-blur-md px-6 flex items-center justify-between sticky top-0 z-20">
      {/* Organization Switcher */}
      <div className="flex items-center gap-3">
        <div className="flex items-center gap-2 px-3 py-1.5 rounded-lg bg-slate-800/80 border border-slate-700/60 text-xs font-medium text-slate-200">
          <Building2 className="w-3.5 h-3.5 text-cyan-400" />
          <span>{activeOrg}</span>
          <span className="text-[10px] px-1 rounded bg-slate-700 text-slate-300 font-mono">PROD</span>
        </div>
        <div className="flex items-center gap-1.5 text-xs text-emerald-400 font-medium px-2.5 py-1 rounded-md bg-emerald-500/10 border border-emerald-500/20">
          <ShieldCheck className="w-3.5 h-3.5" />
          <span>HITL Approval Guard Active</span>
        </div>
      </div>

      {/* User profile & notifications */}
      <div className="flex items-center gap-4">
        <button
          title="Notifications"
          className="relative p-2 rounded-lg text-slate-400 hover:text-slate-200 hover:bg-slate-800 transition-colors"
        >
          <Bell className="w-4 h-4" />
          <span className="absolute top-1.5 right-1.5 w-2 h-2 rounded-full bg-amber-500"></span>
        </button>

        <div className="flex items-center gap-2.5 pl-3 border-l border-slate-800">
          <div className="w-8 h-8 rounded-full bg-gradient-to-tr from-cyan-600 to-indigo-600 flex items-center justify-center font-bold text-xs text-white shadow-sm">
            AR
          </div>
          <div className="text-left">
            <div className="text-xs font-semibold text-slate-200">{user?.full_name}</div>
            <div className="text-[10px] text-cyan-400 font-medium tracking-wide">ORGANIZATION ADMIN</div>
          </div>
        </div>
      </div>
    </header>
  );
};
