import {
  ReactFlow,
  Background,
  Position,
  Controls,
  MarkerType,
} from "@xyflow/react";
import "@xyflow/react/dist/style.css";
import { useState } from "react";
import { names, type Incident } from "./model";
import { Factory, Package, Truck, Workflow } from "lucide-react";
export default function Network({
  incident: i,
  step,
}: {
  incident: Incident;
  step: number;
}) {
  const [list, setList] = useState(innerWidth < 800);
  const states = [
    "125°C → 85°C",
    "Approval withdrawn",
    "Draft " + i.rows[1].state.draft,
    "Similar order · unchanged",
    "Shipment dispatched",
    i.closed
      ? "Credit issued"
      : i.rows[2].state.credit === "declined"
        ? "Credit declined"
        : "Review required",
    "Thermal check failed",
  ];
  const points = [
    [0, 135],
    [228, 40],
    [460, 198],
    [55, 310],
    [690, 40],
    [690, 240],
    [228, 205],
  ];
  const nodes = points.map(([x, y], n) => {
    const Icon = [Package, Factory, Workflow, Workflow, Truck, Truck, Factory][
      n
    ];
    const active = step >= [1, 2, 3, 3, 4, 5, 2][n];
    return {
      id: String(n),
      position: { x, y },
      sourcePosition: n === 4 ? Position.Bottom : Position.Right,
      targetPosition: n === 5 ? Position.Top : Position.Left,
      className: active ? "engaged" : "",
      data: {
        label: (
          <>
            <Icon size={20} />
            <small>{names[n === 0 ? 0 : n < 4 || n === 6 ? 1 : 2]}</small>
            <strong>{active ? states[n] : "Waiting"}</strong>
          </>
        ),
      },
    };
  });
  const edges = [
    [0, 1],
    [0, 6],
    [6, 2],
    [1, 2],
    [1, 4],
    [4, 5],
  ].map(([a, b]) => ({
    id: a + "-" + b,
    source: String(a),
    target: String(b),
    animated: step > 0 && step < 5,
    style: { stroke: "#c3a4ff", strokeWidth: 2 },
    markerEnd: { type: MarkerType.ArrowClosed, color: "#c3a4ff" },
  }));
  return (
    <>
      <button onClick={() => setList(!list)}>
        {list ? "Show graph" : "Show list"}
      </button>
      {list ? (
        <ol>
          {nodes.map((n) => (
            <li key={n.id}>{n.data.label}</li>
          ))}
        </ol>
      ) : (
        <div className="canvas">
          <ReactFlow
            nodes={nodes}
            edges={edges}
            fitView
            nodesDraggable={false}
            nodesConnectable={false}
            zoomOnScroll={false}
          >
            <Background />
            <Controls showInteractive={false} />
          </ReactFlow>
        </div>
      )}
    </>
  );
}
