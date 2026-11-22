import React from 'react';
import { ScrollText, ShieldCheck, Key } from 'lucide-react';

const mockLogs = [
  { id: '1', action: 'APPROVE_ACTION', resource: 'Approval', user: 'admin@flowpilot.ai', timestamp: '2 mins ago', details: 'Action SEND_EMAIL_AND_SCHEDULE_MEETING approved' },
  { id: '2', action: 'TRIGGER_WORKFLOW', resource: 'WorkflowRun', user: 'admin@flowpilot.ai', timestamp: '5 mins ago', details: 'Decomposed intent: Customer complaint resolution' },
  { id: '3', action: 'EXECUTE_TOOL_GMAIL', resource: 'ToolExecution', user: 'system', timestamp: '7 mins ago', details: 'Tool search_emails returned 2 matching complaints' },
  { id: '4', action: 'EXECUTE_TOOL_HUBSPOT', resource: 'ToolExecution', user: 'system', timestamp: '7 mins ago', details: 'Contact Alice Smith resolved with VIP tier' },
  { id: '5', action: 'CONNECT_INTEGRATION_GMAIL', resource: 'Integration', user: 'admin@flowpilot.ai', timestamp: '2 hours ago', details: 'OAuth2 credential stored with AES-GCM encryption' },
];

export const AuditLogsPage: React.FC = () => {
  return (
    <div className="space-y-6 max-w-7xl mx-auto">
      <div>
        <h1 className="text-xl font-bold text-white tracking-tight flex items-center gap-2">
          <ScrollText className="w-5 h-5 text-cyan-400" /> Immutable Audit Trail
        </h1>
        <p className="text-xs text-slate-400 mt-1">
          Cryptographically recorded operational events and tool execution traces.
        </p>
      </div>

      <div className="p-5 rounded-2xl bg-slate-900/80 border border-slate-800 space-y-3">
        {mockLogs.map((log) => (
          <div key={log.id} className="p-3.5 rounded-xl bg-slate-950 border border-slate-800 flex items-center justify-between text-xs">
            <div className="space-y-0.5">
              <div className="flex items-center gap-2">
                <span className="font-mono text-cyan-400 font-semibold">{log.action}</span>
                <span className="text-slate-500">•</span>
                <span className="text-slate-300 font-mono">{log.resource}</span>
              </div>
              <p className="text-slate-400">{log.details}</p>
            </div>
            <div className="text-right">
              <div className="text-slate-300 font-medium">{log.user}</div>
              <div className="text-[10px] text-slate-500">{log.timestamp}</div>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
};
