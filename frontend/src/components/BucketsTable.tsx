"use client";

import { Lock, Unlock, ShieldAlert } from "lucide-react";
import type { S3Bucket } from "@/lib/types";

interface BucketsTableProps {
  buckets: S3Bucket[];
  loading?: boolean;
}

function EncryptionBadge({ encryption }: { encryption: string }) {
  if (encryption === "None" || !encryption) {
    return (
      <span className="inline-flex items-center gap-1 px-2 py-0.5 rounded-full text-xs bg-red-500/10 text-red-400 border border-red-500/20">
        <Unlock className="w-3 h-3" /> None
      </span>
    );
  }
  return (
    <span className="inline-flex items-center gap-1 px-2 py-0.5 rounded-full text-xs bg-emerald-500/10 text-emerald-400 border border-emerald-500/20">
      <Lock className="w-3 h-3" /> {encryption}
    </span>
  );
}

export function BucketsTable({ buckets, loading }: BucketsTableProps) {
  if (loading) {
    return (
      <div className="space-y-2">
        {[...Array(4)].map((_, i) => (
          <div key={i} className="h-12 bg-slate-800/40 rounded-lg animate-pulse" />
        ))}
      </div>
    );
  }

  if (!buckets.length) {
    return (
      <div className="text-center py-16 text-slate-500">
        <ShieldAlert className="w-8 h-8 mx-auto mb-2 opacity-40" />
        <p>No S3 buckets discovered.</p>
        <p className="text-xs mt-1">Run a scan to populate data.</p>
      </div>
    );
  }

  return (
    <div className="overflow-x-auto">
      <table className="data-table">
        <thead>
          <tr>
            <th>Bucket Name</th>
            <th>Region</th>
            <th>Encryption</th>
            <th>Access</th>
          </tr>
        </thead>
        <tbody>
          {buckets.map((bucket) => (
            <tr key={bucket.name}>
              <td>
                <span className="mono text-xs">{bucket.name}</span>
              </td>
              <td className="text-slate-400 text-xs">{bucket.region}</td>
              <td>
                <EncryptionBadge encryption={bucket.encryption} />
              </td>
              <td>
                {bucket.is_public ? (
                  <span className="badge-public">
                    <Unlock className="w-3 h-3" /> Public
                  </span>
                ) : (
                  <span className="badge-private">
                    <Lock className="w-3 h-3" /> Private
                  </span>
                )}
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
