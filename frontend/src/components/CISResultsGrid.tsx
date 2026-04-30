"use client";

import { useState } from "react";
import { CheckCircle, XCircle, AlertCircle, ChevronDown } from "lucide-react";
import type { CISResult } from "@/lib/types";

interface CISResultsGridProps {
  results: CISResult[];
  loading?: boolean;
}

function CISCard({ result }: { result: CISResult }) {
  const [expanded, setExpanded] = useState(false);

  const config = {
    PASS: {
      icon: <CheckCircle className="w-5 h-5 text-emerald-400 flex-shrink-0" />,
      badge: "badge-pass",
      border: "border-emerald-500/20 hover:border-emerald-500/40",
      glow: "hover:shadow-[0_0_20px_rgba(16,185,129,0.08)]",
    },
    FAIL: {
      icon: <XCircle className="w-5 h-5 text-red-400 flex-shrink-0" />,
      badge: "badge-fail",
      border: "border-red-500/20 hover:border-red-500/40",
      glow: "hover:shadow-[0_0_20px_rgba(239,68,68,0.08)]",
    },
    ERROR: {
      icon: <AlertCircle className="w-5 h-5 text-yellow-400 flex-shrink-0" />,
      badge: "badge-error",
      border: "border-yellow-500/20 hover:border-yellow-500/40",
      glow: "hover:shadow-[0_0_20px_rgba(245,158,11,0.08)]",
    },
  }[result.status];

  return (
    <div
      className={`glass-card p-4 transition-all duration-300 animate-fade-in ${config.border} ${config.glow} cursor-pointer`}
      onClick={() => setExpanded((e) => !e)}
    >
      <div className="flex items-start gap-3">
        {config.icon}
        <div className="flex-1 min-w-0">
          <div className="flex items-start justify-between gap-2 flex-wrap">
            <div>
              <span className="text-xs font-mono text-slate-500 block mb-0.5">
                {result.check_id}
              </span>
              <p className="text-sm font-semibold text-slate-100 leading-snug">
                {result.title}
              </p>
            </div>
            <span className={config.badge}>{result.status}</span>
          </div>

          {result.resource_id && (
            <p className="text-xs text-slate-500 mt-1 font-mono">
              Resource: {result.resource_id}
            </p>
          )}

          <div
            className={`overflow-hidden transition-all duration-300 ${
              expanded ? "max-h-48 mt-3" : "max-h-0"
            }`}
          >
            <p className="text-xs text-slate-400 bg-slate-900/60 rounded-lg p-3 border border-slate-700/50 leading-relaxed">
              {result.evidence}
            </p>
            <p className="text-xs text-slate-600 mt-2">
              {new Date(result.timestamp).toLocaleString()}
            </p>
          </div>
        </div>
        <ChevronDown
          className={`w-4 h-4 text-slate-500 transition-transform flex-shrink-0 mt-0.5 ${
            expanded ? "rotate-180" : ""
          }`}
        />
      </div>
    </div>
  );
}

function groupByCheckId(results: CISResult[]) {
  const map = new Map<string, CISResult[]>();
  for (const r of results) {
    const arr = map.get(r.check_id) ?? [];
    arr.push(r);
    map.set(r.check_id, arr);
  }
  return map;
}

export function CISResultsGrid({ results, loading }: CISResultsGridProps) {
  if (loading) {
    return (
      <div className="grid md:grid-cols-2 gap-3">
        {[...Array(7)].map((_, i) => (
          <div key={i} className="h-20 bg-slate-800/40 rounded-xl animate-pulse" />
        ))}
      </div>
    );
  }

  if (!results.length) {
    return (
      <div className="text-center py-16 text-slate-500">
        <AlertCircle className="w-8 h-8 mx-auto mb-2 opacity-40" />
        <p>No CIS results yet. Run a scan.</p>
      </div>
    );
  }

  const pass = results.filter((r) => r.status === "PASS").length;
  const fail = results.filter((r) => r.status === "FAIL").length;
  const error = results.filter((r) => r.status === "ERROR").length;

  return (
    <div className="space-y-4">
      {/* Summary bar */}
      <div className="flex flex-wrap gap-4 text-sm pb-2 border-b border-slate-800">
        <span className="text-emerald-400 font-semibold">{pass} Passing</span>
        <span className="text-red-400 font-semibold">{fail} Failing</span>
        {error > 0 && (
          <span className="text-yellow-400 font-semibold">{error} Errors</span>
        )}
        <span className="text-slate-500 ml-auto text-xs">
          Click a card to see evidence
        </span>
      </div>

      {/* Cards — sorted FAIL first */}
      <div className="grid md:grid-cols-2 gap-3">
        {[...results]
          .sort((a, b) => {
            const order = { FAIL: 0, ERROR: 1, PASS: 2 };
            return order[a.status] - order[b.status];
          })
          .map((result) => (
            <CISCard key={result.result_id} result={result} />
          ))}
      </div>
    </div>
  );
}
