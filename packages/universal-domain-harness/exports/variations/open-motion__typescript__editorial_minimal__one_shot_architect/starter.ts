// Grid-governed TypeScript entry for OpenMotionAnimation Harness (Editorial Minimal)
export interface HarnessReceipt { profile: string; lang: string; style: string; provenance_tag: string; }
export function buildReceipt(): HarnessReceipt {
  return { profile: 'open-motion', lang: 'typescript', style: 'editorial_minimal', provenance_tag: 'modeled' };
}
