import React, { useState, useEffect } from 'react';
import { ShieldAlert, CheckCircle2, XCircle, Edit3, UserCheck, AlertTriangle, Mail, Calendar, Eye } from 'lucide-react';
import { api } from '../services/api';
import { Approval } from '../types';

export const ApprovalsPage: React.FC = () => {
  const [approvals, setApprovals] = useState<Approval[]>([]);
  const [activeTab, setActiveTab] = useState<'PENDING' | 'HISTORICAL'>('PENDING');
  const [selectedApproval, setSelectedApproval] = useState<Approval | null>(null);
  const [editedEmailBody, setEditedEmailBody] = useState<string>('');
  const [isEditing, setIsEditing] = useState<boolean>(false);
  const [comments, setComments] = useState<string>('');

  const loadApprovals = () => {
    api.getApprovals().then(data => {
      const list = Array.isArray(data) ? data : ((data as any)?.results || []);
      setApprovals(list);
    }).catch(() => {});
  };

  useEffect(() => {
    loadApprovals();
  }, []);

  const handleApprove = async (id: string) => {
    try {
      await api.approveAction(id, comments || 'Approved by Manager');
      loadApprovals();
      setSelectedApproval(null);
    } catch (err: any) {
      alert(`Approval error: ${err.message}`);
    }
  };

  const handleReject = async (id: string) => {
    const reason = prompt('Please enter the reason for rejection:');
    if (!reason) return;
    try {
      await api.rejectAction(id, reason);
      loadApprovals();
      setSelectedApproval(null);
    } catch (err: any) {
      alert(`Rejection error: ${err.message}`);
    }
  };

  const handleEditAndApprove = async (id: string) => {
    if (!selectedApproval) return;
    try {
      const updatedPayload = { ...selectedApproval.payload };
      if (updatedPayload.email_draft) {
        updatedPayload.email_draft.body = editedEmailBody;
      }
      await api.editAndApproveAction(id, updatedPayload, comments || 'Edited & approved');
      loadApprovals();
      setSelectedApproval(null);
      setIsEditing(false);
    } catch (err: any) {
      alert(`Edit error: ${err.message}`);
    }
  };

  const filteredApprovals = approvals.filter(a => 
    activeTab === 'PENDING' ? a.status === 'PENDING' : a.status !== 'PENDING'
  );

  return (
    <div className="space-y-6 max-w-7xl mx-auto">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-xl font-bold text-white tracking-tight flex items-center gap-2">
            <ShieldAlert className="w-5 h-5 text-amber-400" /> Human-in-the-Loop Approval Center
          </h1>
          <p className="text-xs text-slate-400 mt-1">
            Mandatory authorization checkpoint. Review proposed emails, meeting invites, and CRM updates before dispatch.
          </p>
        </div>

        {/* Tab Filters */}
        <div className="flex bg-slate-900 border border-slate-800 rounded-xl p-1 gap-1">
          <button
            onClick={() => setActiveTab('PENDING')}
            className={`px-3 py-1.5 rounded-lg text-xs font-semibold transition-all ${
              activeTab === 'PENDING' ? 'bg-amber-500/20 text-amber-300 border border-amber-500/30' : 'text-slate-400 hover:text-slate-200'
            }`}
          >
            Pending Review ({approvals.filter(a => a.status === 'PENDING').length})
          </button>
          <button
            onClick={() => setActiveTab('HISTORICAL')}
            className={`px-3 py-1.5 rounded-lg text-xs font-semibold transition-all ${
              activeTab === 'HISTORICAL' ? 'bg-cyan-500/20 text-cyan-300 border border-cyan-500/30' : 'text-slate-400 hover:text-slate-200'
            }`}
          >
            History & Audit
          </button>
        </div>
      </div>

      {/* Approvals List */}
      <div className="space-y-4">
        {filteredApprovals.length === 0 ? (
          <div className="p-8 rounded-2xl bg-slate-900/60 border border-slate-800 text-center">
            <CheckCircle2 className="w-8 h-8 text-emerald-400 mx-auto mb-2" />
            <h3 className="text-sm font-semibold text-white">All caught up!</h3>
            <p className="text-xs text-slate-400 mt-1">There are no pending actions requiring human review at this time.</p>
          </div>
        ) : (
          filteredApprovals.map((appr) => {
            const draft = appr.payload?.email_draft;
            const meet = appr.payload?.meeting_proposal;

            return (
              <div key={appr.id} className="p-5 rounded-2xl bg-slate-900/80 border border-slate-800 space-y-4">
                <div className="flex items-start justify-between">
                  <div className="space-y-1">
                    <div className="flex items-center gap-2">
                      <span className="px-2 py-0.5 rounded text-[10px] font-semibold bg-rose-500/20 text-rose-300 border border-rose-500/30">
                        {appr.risk_level} RISK
                      </span>
                      <span className="text-xs font-semibold text-white">{appr.action_type.replace(/_/g, ' ')}</span>
                      <span className="text-[11px] text-slate-400 font-mono">Agent: {appr.agent_name}</span>
                    </div>
                    <p className="text-xs text-slate-300">
                      Context: <span className="text-cyan-400 font-medium">{appr.workflow_request}</span>
                    </p>
                  </div>

                  <span className={`px-2.5 py-1 rounded-full text-xs font-semibold border ${
                    appr.status === 'PENDING'
                      ? 'bg-amber-500/10 text-amber-300 border-amber-500/30 animate-pulse'
                      : appr.status === 'APPROVED'
                      ? 'bg-emerald-500/10 text-emerald-400 border-emerald-500/30'
                      : 'bg-rose-500/10 text-rose-400 border-rose-500/30'
                  }`}>
                    {appr.status}
                  </span>
                </div>

                {/* Proposed Changes Preview Box */}
                <div className="p-4 rounded-xl bg-slate-950/70 border border-slate-800/80 space-y-3">
                  <div className="flex items-center justify-between text-xs font-semibold text-slate-400">
                    <span className="flex items-center gap-1.5"><Mail className="w-3.5 h-3.5 text-cyan-400" /> Proposed Outbound Email</span>
                    <span className="text-slate-400">To: <span className="text-slate-200">{draft?.to || appr.customer_info?.email}</span></span>
                  </div>
                  <div className="text-xs font-medium text-slate-200">Subject: {draft?.subject}</div>
                  <div className="text-xs text-slate-300 font-mono bg-slate-900/90 p-3 rounded-lg border border-slate-800 whitespace-pre-wrap">
                    {draft?.body || 'Custom apology and goodwill compensation'}
                  </div>

                  {meet && (
                    <div className="pt-2 border-t border-slate-800 flex items-center justify-between text-xs">
                      <span className="flex items-center gap-1.5 text-slate-400">
                        <Calendar className="w-3.5 h-3.5 text-emerald-400" /> Proposed Follow-up Meeting:
                      </span>
                      <span className="text-emerald-300 font-semibold">{meet.slot?.display || 'Tomorrow at 10:00 AM EST'}</span>
                    </div>
                  )}
                </div>

                {/* Actions Footer */}
                {appr.status === 'PENDING' && (
                  <div className="flex items-center justify-end gap-2 pt-2">
                    <button
                      onClick={() => handleReject(appr.id)}
                      className="px-4 py-2 rounded-xl bg-slate-800 hover:bg-rose-500/20 text-rose-300 border border-slate-700 hover:border-rose-500/30 text-xs font-semibold transition-all flex items-center gap-1.5"
                    >
                      <XCircle className="w-3.5 h-3.5" /> Reject
                    </button>
                    <button
                      onClick={() => {
                        setSelectedApproval(appr);
                        setEditedEmailBody(draft?.body || '');
                        setIsEditing(true);
                      }}
                      className="px-4 py-2 rounded-xl bg-slate-800 hover:bg-cyan-500/20 text-cyan-300 border border-slate-700 hover:border-cyan-500/30 text-xs font-semibold transition-all flex items-center gap-1.5"
                    >
                      <Edit3 className="w-3.5 h-3.5" /> Edit & Approve
                    </button>
                    <button
                      onClick={() => handleApprove(appr.id)}
                      className="px-5 py-2 rounded-xl bg-gradient-to-r from-emerald-500 to-teal-600 hover:from-emerald-400 hover:to-teal-500 text-white text-xs font-semibold shadow-lg shadow-emerald-500/20 transition-all flex items-center gap-1.5"
                    >
                      <CheckCircle2 className="w-3.5 h-3.5" /> Approve & Resume Execution
                    </button>
                  </div>
                )}
              </div>
            );
          })
        )}
      </div>

      {/* Edit & Approve Modal */}
      {isEditing && selectedApproval && (
        <div className="fixed inset-0 bg-slate-950/80 backdrop-blur-sm z-50 flex items-center justify-center p-4">
          <div className="bg-slate-900 border border-slate-800 rounded-2xl max-w-2xl w-full p-6 space-y-4 shadow-2xl">
            <h3 className="text-base font-bold text-white flex items-center gap-2">
              <Edit3 className="w-4 h-4 text-cyan-400" /> Edit Action Payload Before Approval
            </h3>
            <p className="text-xs text-slate-400">
              Customize the email text before authorization. Your modification will be stamped with your manager audit credentials.
            </p>

            <div className="space-y-2">
              <label className="text-xs font-semibold text-slate-300">Email Body Draft</label>
              <textarea
                rows={8}
                value={editedEmailBody}
                onChange={(e) => setEditedEmailBody(e.target.value)}
                className="w-full p-3 rounded-xl bg-slate-950 border border-slate-700 text-xs text-white font-mono focus:outline-none focus:border-cyan-500"
              />
            </div>

            <div className="flex items-center justify-end gap-2 pt-2">
              <button
                onClick={() => setIsEditing(false)}
                className="px-4 py-2 rounded-xl bg-slate-800 text-slate-300 text-xs font-semibold"
              >
                Cancel
              </button>
              <button
                onClick={() => handleEditAndApprove(selectedApproval.id)}
                className="px-5 py-2 rounded-xl bg-cyan-500 hover:bg-cyan-400 text-white text-xs font-semibold shadow-lg shadow-cyan-500/20"
              >
                Save & Dispatch Action
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
};
