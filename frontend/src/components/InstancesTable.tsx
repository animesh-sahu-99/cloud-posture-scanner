"use client";

import { Globe, WifiOff } from "lucide-react";
import type { EC2Instance } from "@/lib/types";

interface InstancesTableProps {
  instances: EC2Instance[];
  loading?: boolean;
}

function StateIndicator({ state }: { state: string }) {
  const colors: Record<string, string> = {
    running: "bg-emerald-400",
    stopped: "bg-slate-500",
    terminated: "bg-red-500",
    pending: "bg-yellow-400",
  };
  return (
    <span className="flex items-center gap-2">
      <span
        className={`w-2 h-2 rounded-full ${colors[state] ?? "bg-slate-400"} ${
          state === "running" ? "animate-pulse" : ""
        }`}
      />
      <span className="capitalize text-slate-300">{state}</span>
    </span>
  );
}

export function InstancesTable({ instances, loading }: InstancesTableProps) {
  if (loading) {
    return (
      <div className="space-y-2">
        {[...Array(3)].map((_, i) => (
          <div key={i} className="h-12 bg-slate-800/40 rounded-lg animate-pulse" />
        ))}
      </div>
    );
  }

  if (!instances.length) {
    return (
      <div className="text-center py-16 text-slate-500">
        <WifiOff className="w-8 h-8 mx-auto mb-2 opacity-40" />
        <p>No EC2 instances discovered.</p>
        <p className="text-xs mt-1">Run a scan to populate data.</p>
      </div>
    );
  }

  return (
    <div className="overflow-x-auto">
      <table className="data-table">
        <thead>
          <tr>
            <th>Instance ID</th>
            <th>Type</th>
            <th>Region</th>
            <th>State</th>
            <th>Public IP</th>
            <th>Security Groups</th>
          </tr>
        </thead>
        <tbody>
          {instances.map((inst) => (
            <tr key={inst.instance_id}>
              <td>
                <span className="mono text-xs">{inst.instance_id}</span>
              </td>
              <td>
                <span className="inline-flex items-center px-2 py-0.5 rounded text-xs font-medium bg-slate-700/60 text-slate-200">
                  {inst.instance_type}
                </span>
              </td>
              <td className="text-slate-400 text-xs">{inst.region}</td>
              <td>
                <StateIndicator state={inst.state} />
              </td>
              <td>
                {inst.public_ip ? (
                  <span className="flex items-center gap-1.5 text-orange-400 text-xs font-mono">
                    <Globe className="w-3.5 h-3.5" />
                    {inst.public_ip}
                  </span>
                ) : (
                  <span className="text-slate-600 text-xs">—</span>
                )}
              </td>
              <td>
                <div className="flex flex-wrap gap-1">
                  {inst.security_groups.map((sg) => (
                    <span
                      key={sg.id}
                      className="inline-flex items-center px-2 py-0.5 rounded text-xs bg-indigo-500/10 text-indigo-300 border border-indigo-500/20"
                      title={sg.id}
                    >
                      {sg.name}
                    </span>
                  ))}
                </div>
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
