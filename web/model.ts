export const names = ["Supplier", "Manufacturer", "Logistics"];
export type Row = {
  plan: string;
  outcome: string;
  state: {
    credit?: string;
    draft?: string;
    similar?: string;
    shipment?: string;
  };
  receipts: {
    status: string;
    signature: string;
    revision: number;
    evidence: string;
  }[];
};
export type Incident = {
  closed: boolean;
  rows: Row[];
  id: string;
  commitment: string;
  events: { org: string; event: Record<string, unknown> }[];
};
export type Session = {
  csrf: string;
  incident: Incident | null;
  attacks: { kind: string; blocked: boolean; code: number }[];
};
export function label(i: Incident) {
  return i.closed
    ? "Resolved"
    : i.rows[2].state.credit === "declined"
      ? "Escalated"
      : "Needs review";
}
export function eventName(e: Record<string, unknown>) {
  return String(
    e.role ??
      (e.read
        ? "Field read"
        : e.review
          ? "Credit " + e.review
          : e.issued
            ? "Notice signed"
            : e.receipt
              ? "Receipt updated"
              : "Recovery recorded"),
  );
}
