"use client";

import { Server, Database, ShieldCheck, ShieldAlert, Clock } from "lucide-react";
import type { ScanMeta } from "@/lib/types";

interface SummaryCardsProps {
  scan?: ScanMeta;
  loading?: boolean;
}

function StatCard({
  icon,
  label,
  value,
  sub,
  color,
}: {
  icon: React.ReactNode;
  label: string;
  value: string | number;
  sub?: string;
  color: string;
}) {
  return (
    <div className="glass-card p-5 animate-slide-up">
      <div className="flex items-start justify-between mb-3">
        <div
          className={`w-10 h-10 rounded-lg flex items-center justify-center ${color}`}
        >
          {icon}
        </div>
      </div>
      <div className="text-3xl font-bold text-white mb-1">{value}</div>
      <div className="text-sm font-medium text-slate-300">{label}</div>
      {sub && <div className="text-xs text-slate-500 mt-1">{sub}</div>}
    </div>
  );
}

function PassRing({
  passed,
  total,
}: {
  passed: number;
  total: number;
}) {
  const pct = total > 0 ? Math.round((passed / total) * 100) : 0;
  const radius = 28;
  const circ = 2 * Math.PI * radius;
  const dash = (pct / 100) * circ;

  return (
    <div className="glass-card p-5 animate-slide-up">
      <div className="flex items-center gap-5">
        <svg width={72} height={72} viewBox="0 0 72 72">
          <circle cx={36} cy={36} r={radius} fill="none" stroke="#1e293b" strokeWidth={8} />
          <circle
            cx={36}
            cy={36}
            r={radius}
            fill="none"
            stroke={pct >= 70 ? "#34d399" : pct >= 40 ? "#fbbf24" : "#f87171"}
            strokeWidth={8}
            strokeDasharray={`${dash} ${circ - dash}`}
            strokeDashoffset={circ / 4}
            strokeLinecap="round"
          />
          <text
            x="50%"
            y="50%"
            textAnchor="middle"
            dy="0.35em"
            fill="white"
            fontSize={14}
            fontWeight={700}
            fontFamily="Inter"
          >
            {pct}%
          </text>
        </svg>
        <div>
          <div className="text-3xl font-bold text-white">
            {passed}
            <span className="text-slate-500 text-lg font-normal">/{total}</span>
          </div>
          <div className="text-sm font-medium text-slate-300">CIS Checks Passing</div>
          <div className="text-xs text-slate-500 mt-1">
            {total - passed} failing
          </div>
        </div>
      </div>
    </div>
  );
}

export function SummaryCards({ scan, loading }: SummaryCardsProps) {
  if (loading) {
    return (
      <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
        {[...Array(4)].map((_, i) => (
          <div key={i} className="glass-card p-5 h-28 animate-pulse bg-slate-800/40" />
        ))}
      </div>
    );
  }

  return (
    <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
      <StatCard
        icon={<Server className="w-5 h-5 text-indigo-400" />}
        label="EC2 Instances"
        value={scan?.instance_count ?? "—"}
        color="bg-indigo-500/10 border border-indigo-500/20"
      />
      <StatCard
        icon={<Database className="w-5 h-5 text-cyan-400" />}
        label="S3 Buckets"
        value={scan?.bucket_count ?? "—"}
        color="bg-cyan-500/10 border border-cyan-500/20"
      />
      <PassRing
        passed={scan?.checks_passed ?? 0}
        total={scan?.checks_total ?? 0}
      />
      <StatCard
        icon={<Clock className="w-5 h-5 text-purple-400" />}
        label="Last Scan"
        value={scan ? new Date(scan.timestamp).toLocaleDateString() : "—"}
        sub={scan ? new Date(scan.timestamp).toLocaleTimeString() : "No scans yet"}
        color="bg-purple-500/10 border border-purple-500/20"
      />
    </div>
  );
}
