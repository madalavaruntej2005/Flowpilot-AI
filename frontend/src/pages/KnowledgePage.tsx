import React, { useState } from 'react';
import { BookOpen, Search, FileText, CheckCircle2 } from 'lucide-react';
import { api } from '../services/api';

export const KnowledgePage: React.FC = () => {
  const [query, setQuery] = useState('goodwill credit delay policy');
  const [results, setResults] = useState<any[]>([]);
  const [isSearching, setIsSearching] = useState(false);

  const handleSearch = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!query.trim()) return;
    setIsSearching(true);
    try {
      const res = await api.searchKnowledge(query);
      setResults(res.results || []);
    } catch (err: any) {
      alert(`Search error: ${err.message}`);
    } finally {
      setIsSearching(false);
    }
  };

  return (
    <div className="space-y-6 max-w-7xl mx-auto">
      <div>
        <h1 className="text-xl font-bold text-white tracking-tight flex items-center gap-2">
          <BookOpen className="w-5 h-5 text-cyan-400" /> Organization Knowledge Base & SOPs
        </h1>
        <p className="text-xs text-slate-400 mt-1">
          RAG retrieval store. Agent collective consults these policies for customer goodwill limits and SLAs.
        </p>
      </div>

      {/* Semantic Search Tester */}
      <div className="p-5 rounded-2xl bg-slate-900/80 border border-slate-800 space-y-4">
        <h3 className="text-sm font-bold text-white flex items-center gap-2">
          <Search className="w-4 h-4 text-cyan-400" /> Test Semantic Knowledge Retrieval
        </h3>

        <form onSubmit={handleSearch} className="flex gap-2">
          <input
            type="text"
            value={query}
            onChange={(e) => setQuery(e.target.value)}
            placeholder="Search company policies, SOPs, refund thresholds..."
            className="flex-1 px-4 py-2.5 rounded-xl bg-slate-950 border border-slate-700 text-xs text-white focus:outline-none focus:border-cyan-400"
          />
          <button
            type="submit"
            disabled={isSearching}
            className="px-5 py-2.5 rounded-xl bg-cyan-500 hover:bg-cyan-400 text-white text-xs font-semibold shadow-lg shadow-cyan-500/20 disabled:opacity-50"
          >
            {isSearching ? 'Searching...' : 'Search Context'}
          </button>
        </form>

        {results.length > 0 && (
          <div className="space-y-2 pt-2">
            <span className="text-[11px] font-semibold text-slate-400 uppercase tracking-wider">Top Matched Chunks</span>
            {results.map((res, i) => (
              <div key={i} className="p-3.5 rounded-xl bg-slate-950 border border-slate-800 space-y-1">
                <div className="flex items-center justify-between text-xs">
                  <span className="font-semibold text-cyan-300">{res.document_title}</span>
                  <span className="text-[10px] font-mono text-emerald-400">Relevance Score: {res.score}</span>
                </div>
                <p className="text-xs text-slate-300 whitespace-pre-wrap">{res.content}</p>
              </div>
            ))}
          </div>
        )}
      </div>

      {/* Default Documents List */}
      <div className="p-5 rounded-2xl bg-slate-900/60 border border-slate-800 space-y-3">
        <h3 className="text-sm font-bold text-white">Indexed Knowledge Sources</h3>
        <div className="p-4 rounded-xl bg-slate-950 border border-slate-800/80 flex items-center justify-between">
          <div className="flex items-center gap-3">
            <FileText className="w-5 h-5 text-indigo-400" />
            <div>
              <div className="text-xs font-semibold text-white">Enterprise Customer Care & Fulfillment SOP</div>
              <div className="text-[11px] text-slate-400">Status: INDEXED & EMBEDDED | 840 Bytes</div>
            </div>
          </div>
          <span className="px-2 py-0.5 rounded text-[10px] font-semibold bg-emerald-500/10 text-emerald-400 border border-emerald-500/30">
            Active in RAG
          </span>
        </div>
      </div>
    </div>
  );
};
