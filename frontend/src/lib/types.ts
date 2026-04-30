export interface SecurityGroup {
  id: string;
  name: string;
}

export interface EC2Instance {
  instance_id: string;
  instance_type: string;
  region: string;
  public_ip: string | null;
  state: string;
  security_groups: SecurityGroup[];
  scan_id?: string;
}

export interface S3Bucket {
  name: string;
  region: string;
  encryption: string;
  is_public: boolean;
  scan_id?: string;
}

export interface CISResult {
  result_id: string;
  check_id: string;
  title: string;
  status: "PASS" | "FAIL" | "ERROR";
  evidence: string;
  resource_id?: string;
  scan_id?: string;
  timestamp: string;
}

export interface ScanMeta {
  scan_id: string;
  timestamp: string;
  instance_count: number;
  bucket_count: number;
  checks_passed: number;
  checks_failed: number;
  checks_total: number;
}

export interface ScanSummary extends ScanMeta {}
