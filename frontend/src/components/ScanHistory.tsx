"use client";

import { ChevronDown, History } from "lucide-react";
import type { ScanMeta } from "@/lib/types";

interface ScanHistoryProps {
  scans: ScanMeta[];
  selectedScanId: string | null;
  onSelect: (scanId: string) => void;
}

export function ScanHistory({ scans, selectedScanId, onSelect }: ScanHistoryProps) {
  if (!scans.length) return null;

  const selected = scans.find((s) => s.scan_id === selectedScanId) ?? scans[0];

  return (
    <div className="flex items-center gap-2">
      <History className="w-4 h-4 text-slate-500" />
      <span className="text-xs text-slate-500 hidden sm:inline">Scan history:</span>
      <div className="relative">
        <select
          className="appearance-none pl-3 pr-8 py-2 text-sm rounded-lg cursor-pointer
                     bg-slate-800/60 border border-slate-700 text-slate-200
                     focus:outline-none focus:border-indigo-500 transition-colors"
          value={selectedScanId ?? ""}
          onChange={(e) => onSelect(e.target.value)}
        >
          {scans.map((scan, i) => (
            <option key={scan.scan_id} value={scan.scan_id}>
              {i === 0 ? "Latest — " : ""}
              {new Date(scan.timestamp).toLocaleString()} (
              {scan.checks_passed}/{scan.checks_total} checks pass)
            </option>
          ))}
        </select>
        <ChevronDown className="w-3.5 h-3.5 text-slate-400 absolute right-2.5 top-1/2 -translate-y-1/2 pointer-events-none" />
      </div>
    </div>
  );
}
