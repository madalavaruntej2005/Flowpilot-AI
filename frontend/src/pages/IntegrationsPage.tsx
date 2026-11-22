import React, { useState, useEffect } from 'react';
import { Radio, Mail, Calendar, Building, MessageSquare, CheckCircle2, RefreshCw, Unplug, ShieldCheck } from 'lucide-react';
import { api } from '../services/api';
import { Integration } from '../types';

export const IntegrationsPage: React.FC = () => {
  const [integrations, setIntegrations] = useState<Integration[]>([]);
  const [testingId, setTestingId] = useState<string | null>(null);

  const loadIntegrations = () => {
    api.getIntegrations().then(data => {
      const list = Array.isArray(data) ? data : ((data as any)?.results || []);
      setIntegrations(list);
    }).catch(() => {});
  };

  useEffect(() => {
    loadIntegrations();
  }, []);

  const handleTest = async (id: string) => {
    setTestingId(id);
    try {
      const res = await api.testIntegration(id);
      alert(res.message);
      loadIntegrations();
    } catch (err: any) {
      alert(`Test error: ${err.message}`);
    } finally {
      setTestingId(null);
    }
  };

  const getIcon = (provider: string) => {
    switch (provider) {
      case 'GMAIL': return <Mail className="w-5 h-5 text-indigo-400" />;
      case 'GOOGLE_CALENDAR': return <Calendar className="w-5 h-5 text-emerald-400" />;
      case 'HUBSPOT': return <Building className="w-5 h-5 text-amber-400" />;
      case 'SLACK': return <MessageSquare className="w-5 h-5 text-pink-400" />;
      default: return <Radio className="w-5 h-5 text-cyan-400" />;
    }
  };

  return (
    <div className="space-y-6 max-w-7xl mx-auto">
      <div>
        <h1 className="text-xl font-bold text-white tracking-tight flex items-center gap-2">
          <Radio className="w-5 h-5 text-cyan-400" /> Enterprise SaaS Integrations
        </h1>
        <p className="text-xs text-slate-400 mt-1">
          OAuth2 connected services for authorized email retrieval, calendar booking, CRM sync, and Slack broadcasts.
        </p>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
        {integrations.map((item) => (
          <div key={item.id} className="p-5 rounded-2xl bg-slate-900/80 border border-slate-800 space-y-4">
            <div className="flex items-start justify-between">
              <div className="flex items-center gap-3">
                <div className="p-3 rounded-xl bg-slate-800/80 border border-slate-700">
                  {getIcon(item.provider)}
                </div>
                <div>
                  <h3 className="text-sm font-bold text-white">{item.provider_name}</h3>
                  <p className="text-[11px] text-slate-400 font-mono">{item.account_email}</p>
                </div>
              </div>

              <span className={`px-2.5 py-1 rounded-full text-xs font-semibold border ${
                item.is_connected
                  ? 'bg-emerald-500/10 text-emerald-400 border-emerald-500/30'
                  : 'bg-slate-800 text-slate-400 border-slate-700'
              }`}>
                {item.health_status}
              </span>
            </div>

            <div className="p-3 rounded-xl bg-slate-950/70 border border-slate-800 flex items-center justify-between text-xs">
              <span className="text-slate-400">Security Mode:</span>
              <span className="text-cyan-400 font-mono font-medium">AES-GCM-256 Encrypted</span>
            </div>

            <div className="flex items-center justify-end gap-2 pt-2 border-t border-slate-800">
              <button
                onClick={() => handleTest(item.id)}
                disabled={testingId === item.id}
                className="px-3.5 py-2 rounded-xl bg-slate-800 hover:bg-slate-700 text-slate-200 text-xs font-semibold transition-all flex items-center gap-1.5"
              >
                <RefreshCw className={`w-3.5 h-3.5 ${testingId === item.id ? 'animate-spin' : ''}`} />
                Test Connection
              </button>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
};
