export interface Alert {
  id: number;
  label: string;
  severity: string;
  confidence: number | null;
  sourceIp: string | null;
  protocol: string | null;
  substationId: string | null;
  acknowledged: boolean;
  detectedAt: string;
}

export type Stats = Record<string, number>;
