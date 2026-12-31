import { it, expect } from "vitest";
import { eventName, label, type Incident } from "./model";
it("distinguishes a rejection from resolution", () => {
  const i = {
    closed: false,
    rows: [{}, {}, { state: { credit: "declined" } }],
  } as Incident;
  expect(label(i)).toBe("Escalated");
  expect(eventName({ review: "declined" })).toBe("Credit declined");
});
