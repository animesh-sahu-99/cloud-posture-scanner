"use client";

import { useMutation, useQueryClient } from "@tanstack/react-query";
import { Shield, RefreshCw, ExternalLink } from "lucide-react";
import { api } from "@/lib/api";
import type { ScanMeta } from "@/lib/types";

interface HeaderProps {
  latestScan?: ScanMeta;
}

export function Header({ latestScan }: HeaderProps) {
  const queryClient = useQueryClient();

  const scanMutation = useMutation({
    mutationFn: api.triggerScan,
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["scans"] });
      queryClient.invalidateQueries({ queryKey: ["instances"] });
      queryClient.invalidateQueries({ queryKey: ["buckets"] });
      queryClient.invalidateQueries({ queryKey: ["cis-results"] });
    },
  });

  return (
    <header className="border-b border-slate-800/60 bg-slate-950/80 backdrop-blur-xl sticky top-0 z-50">
      <div className="max-w-7xl mx-auto px-6 py-4 flex items-center justify-between">
        {/* Logo + Title */}
        <div className="flex items-center gap-3">
          <div className="w-10 h-10 rounded-xl bg-indigo-600/20 border border-indigo-500/30 flex items-center justify-center">
            <Shield className="w-5 h-5 text-indigo-400" />
          </div>
          <div>
            <h1 className="text-lg font-bold text-white tracking-tight">
              Cloud Posture Scanner
            </h1>
            <p className="text-xs text-slate-500">
              AWS Security · LocalStack · CIS Benchmarks
            </p>
          </div>
        </div>

        {/* Right side */}
        <div className="flex items-center gap-4">
          {latestScan && (
            <div className="hidden md:flex flex-col items-end">
              <span className="text-xs text-slate-500">Last scan</span>
              <span className="text-xs text-slate-300 font-medium">
                {new Date(latestScan.timestamp).toLocaleString()}
              </span>
            </div>
          )}

          <a
            href="http://localhost:8000/docs"
            target="_blank"
            rel="noreferrer"
            className="hidden sm:flex items-center gap-1.5 px-3 py-2 rounded-lg text-xs text-slate-400 hover:text-slate-200 border border-slate-700 hover:border-slate-500 transition-all"
          >
            <ExternalLink className="w-3.5 h-3.5" />
            Swagger
          </a>

          <button
            className="btn-primary"
            onClick={() => scanMutation.mutate()}
            disabled={scanMutation.isPending}
          >
            <RefreshCw
              className={`w-4 h-4 ${scanMutation.isPending ? "animate-spin" : ""}`}
            />
            {scanMutation.isPending ? "Scanning..." : "Run Scan"}
          </button>
        </div>
      </div>

      {/* Scan status bar */}
      {scanMutation.isPending && (
        <div className="h-0.5 bg-slate-800">
          <div className="h-full bg-gradient-to-r from-indigo-500 via-purple-500 to-indigo-500 animate-pulse" />
        </div>
      )}
      {scanMutation.isSuccess && (
        <div className="px-6 py-1.5 bg-emerald-500/10 border-t border-emerald-500/20 text-xs text-emerald-400 flex items-center gap-2">
          <span className="w-1.5 h-1.5 rounded-full bg-emerald-400 inline-block" />
          Scan complete — scan_id: <span className="font-mono">{scanMutation.data?.scan_id}</span>
        </div>
      )}
      {scanMutation.isError && (
        <div className="px-6 py-1.5 bg-red-500/10 border-t border-red-500/20 text-xs text-red-400">
          Scan failed: {(scanMutation.error as Error).message}
        </div>
      )}
    </header>
  );
}
