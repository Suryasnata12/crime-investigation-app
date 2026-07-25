// Small compatibility helper to parse evidence ID fields coming from the API.
// Accepts arrays of numbers, arrays of strings, comma-separated strings, or null/undefined.
export function parseEvidenceIds(input: any): number[] {
  if (!input && input !== 0) return [];

  // Already an array
  if (Array.isArray(input)) {
    return input
      .map((v) => (typeof v === 'string' ? parseInt(v, 10) : v))
      .filter((n) => Number.isFinite(n));
  }

  // String containing CSV
  if (typeof input === 'string') {
    return input
      .split(',')
      .map((s) => s.trim())
      .filter((s) => s.length > 0)
      .map((s) => parseInt(s, 10))
      .filter((n) => Number.isFinite(n));
  }

  // Single numeric value
  if (typeof input === 'number') return [input];

  return [];
}

export default parseEvidenceIds;
