import { useEffect, useState } from "react";
import {
  BarChart,
  CartesianGrid,
  Bar,
  XAxis,
  YAxis,
  Tooltip,
  ResponsiveContainer,
} from "recharts";
type Score = {
  strategy: string;
  missed: number;
  rework: number;
  review: number;
  precision: number;
  recall: number;
};
export default function Lab() {
  const [rows, set] = useState<Score[]>([]);
  useEffect(() => {
    fetch("/scores.json")
      .then((r) => r.json())
      .then(set)
      .catch(() => set([]));
  }, []);
  if (!rows.length) return <p>No measured runs loaded.</p>;
  return (
    <>
      <p>
        Held-out simulations · deterministic replay · 24,000 item evaluations
      </p>
      <ResponsiveContainer width="100%" height={260}>
        <BarChart data={rows}>
          <CartesianGrid stroke="#343659" />
          <XAxis stroke="#ede6ff" dataKey="strategy" />
          <YAxis stroke="#ede6ff" />
          <Tooltip contentStyle={{ background: "#131636" }} />
          <Bar dataKey="missed" fill="#e9bd72" />
          <Bar dataKey="rework" fill="#ae8ffe" />
        </BarChart>
      </ResponsiveContainer>
      <p>
        Gold shows missed items. Purple shows unnecessary rework. Reviews count
        separately. The hybrid misses two items and sends 5,218 to a human.
      </p>
      <div className="scroll">
        <table>
          <thead>
            <tr>
              {[
                "Strategy",
                "Missed",
                "Rework",
                "Review",
                "Precision",
                "Recall",
              ].map((x) => (
                <th key={x}>{x}</th>
              ))}
            </tr>
          </thead>
          <tbody>
            {rows.map((r) => (
              <tr key={r.strategy}>
                {[
                  r.strategy,
                  r.missed,
                  r.rework,
                  r.review,
                  r.precision,
                  r.recall,
                ].map((x, j) => (
                  <td key={j}>{x}</td>
                ))}
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </>
  );
}
