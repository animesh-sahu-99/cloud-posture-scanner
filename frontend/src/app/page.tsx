"use client";

import { useState } from "react";
import { useQuery } from "@tanstack/react-query";
import { Server, Database, ShieldCheck } from "lucide-react";

import { Header } from "@/components/Header";
import { SummaryCards } from "@/components/SummaryCards";
import { ScanHistory } from "@/components/ScanHistory";
import { InstancesTable } from "@/components/InstancesTable";
import { BucketsTable } from "@/components/BucketsTable";
import { CISResultsGrid } from "@/components/CISResultsGrid";
import { api } from "@/lib/api";

type Tab = "instances" | "buckets" | "cis";

const TABS: { id: Tab; label: string; icon: React.ReactNode }[] = [
  { id: "instances", label: "EC2 Instances", icon: <Server className="w-4 h-4" /> },
  { id: "buckets", label: "S3 Buckets", icon: <Database className="w-4 h-4" /> },
  { id: "cis", label: "CIS Results", icon: <ShieldCheck className="w-4 h-4" /> },
];

export default function DashboardPage() {
  const [activeTab, setActiveTab] = useState<Tab>("cis");
  const [selectedScanId, setSelectedScanId] = useState<string | null>(null);

  // ── Scans list (for history dropdown + latest) ──
  const { data: scans = [], isLoading: scansLoading } = useQuery({
    queryKey: ["scans"],
    queryFn: api.listScans,
    refetchInterval: 30_000,
  });

  const activeScanId = selectedScanId ?? scans[0]?.scan_id ?? null;
  const activeScan = scans.find((s) => s.scan_id === activeScanId) ?? scans[0];

  // ── Data queries (re-fetch when activeScanId changes) ──
  const { data: instances = [], isLoading: instancesLoading } = useQuery({
    queryKey: ["instances", activeScanId],
    queryFn: () => api.getInstances(activeScanId ?? undefined),
    enabled: !!activeScanId,
  });

  const { data: buckets = [], isLoading: bucketsLoading } = useQuery({
    queryKey: ["buckets", activeScanId],
    queryFn: () => api.getBuckets(activeScanId ?? undefined),
    enabled: !!activeScanId,
  });

  const { data: cisResults = [], isLoading: cisLoading } = useQuery({
    queryKey: ["cis-results", activeScanId],
    queryFn: () => api.getCisResults(activeScanId ?? undefined),
    enabled: !!activeScanId,
  });

  return (
    <div className="min-h-screen">
      <Header latestScan={activeScan} />

      <main className="max-w-7xl mx-auto px-6 py-8 space-y-8 animate-fade-in">
        {/* Summary Cards */}
        <SummaryCards scan={activeScan} loading={scansLoading} />

        {/* Toolbar: tabs + scan history */}
        <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
          {/* Tabs */}
          <div className="flex items-center gap-1 bg-slate-900/60 border border-slate-800 rounded-xl p-1">
            {TABS.map((tab) => (
              <button
                key={tab.id}
                className={`tab-btn flex items-center gap-2 ${
                  activeTab === tab.id ? "tab-btn-active" : "tab-btn-inactive"
                }`}
                onClick={() => setActiveTab(tab.id)}
              >
                {tab.icon}
                <span>{tab.label}</span>
                {/* Count badge */}
                <span
                  className={`text-xs px-1.5 py-0.5 rounded-full font-mono ${
                    activeTab === tab.id
                      ? "bg-indigo-500/30 text-indigo-200"
                      : "bg-slate-700 text-slate-400"
                  }`}
                >
                  {tab.id === "instances"
                    ? instances.length
                    : tab.id === "buckets"
                    ? buckets.length
                    : cisResults.length}
                </span>
              </button>
            ))}
          </div>

          {/* Scan history */}
          <ScanHistory
            scans={scans}
            selectedScanId={activeScanId}
            onSelect={setSelectedScanId}
          />
        </div>

        {/* Content panel */}
        <div className="glass-card p-6 min-h-[420px]">
          {activeTab === "instances" && (
            <InstancesTable instances={instances} loading={instancesLoading} />
          )}
          {activeTab === "buckets" && (
            <BucketsTable buckets={buckets} loading={bucketsLoading} />
          )}
          {activeTab === "cis" && (
            <CISResultsGrid results={cisResults} loading={cisLoading} />
          )}
        </div>

        {/* Footer */}
        <footer className="text-center text-xs text-slate-600 pb-4">
          Cloud Posture Scanner · LocalStack (AWS simulation) · CIS AWS Foundations Benchmark v1.5
        </footer>
      </main>
    </div>
  );
}
