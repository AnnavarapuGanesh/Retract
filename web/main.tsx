import { Suspense, lazy, useEffect, useState } from "react";
import { createRoot } from "react-dom/client";
import { motion, MotionConfig } from "motion/react";
import {
  Orbit,
  ArrowRight,
  Play,
  RotateCcw,
  LayoutDashboard,
  GitFork,
  History,
  Fingerprint,
  ShieldCheck,
  FlaskConical,
  ShieldAlert,
  ScrollText,
  Map,
  Package,
  Factory,
  Truck,
  RefreshCw,
} from "lucide-react";
import { label, names, eventName, type Session } from "./model";
import "./style.css";
const Network = lazy(() => import("./Network"));
const Lab = lazy(() => import("./Lab"));
const pages = [
  "Command centre",
  "Propagation",
  "Timeline",
  "Evidence",
  "Approvals",
  "Experiments",
  "Attack lab",
  "Audit log",
  "Guided demo",
];
const icons = [
  LayoutDashboard,
  GitFork,
  History,
  Fingerprint,
  ShieldCheck,
  FlaskConical,
  ShieldAlert,
  ScrollText,
  Map,
];
function Signal() {
  return (
    <svg viewBox="0 0 540 520" className="signal" aria-hidden="true">
      <defs>
        <radialGradient id="light">
          <stop stopColor="#f8e0ff" />
          <stop offset=".16" stopColor="#ab79fc" />
          <stop offset="1" stopColor="#4923ac" stopOpacity="0" />
        </radialGradient>
        <linearGradient id="line">
          <stop stopColor="#8564ea" />
          <stop offset=".55" stopColor="#efdafa" />
          <stop offset="1" stopColor="#987aed" />
        </linearGradient>
      </defs>
      <circle cx="270" cy="260" r="255" fill="url(#light)" opacity=".65" />
      <g fill="none" stroke="url(#line)">
        {Array.from({ length: 44 }, (_, j) => (
          <ellipse
            key={j}
            cx="270"
            cy="260"
            rx={130 + j * 2.15}
            ry={67 + j * 2}
            transform={"rotate(" + j * 4.1 + " 270 260)"}
            opacity={0.28 + j * 0.009}
            strokeWidth=".8"
          />
        ))}
        {[65, 103, 175, 233].map((r) => (
          <circle
            key={r}
            cx="270"
            cy="260"
            r={r}
            strokeDasharray="2 6"
            opacity=".7"
          />
        ))}
      </g>
      {[
        [270, 260],
        [113, 183],
        [418, 353],
        [341, 96],
      ].map(([x, y], j) => (
        <g key={j} transform={"translate(" + x + " " + y + ")"}>
          <circle r={j ? 34 : 70} fill="url(#light)" />
          <circle
            r={j ? 9 : 33}
            fill="#171532"
            stroke="#ffe1a0"
            strokeWidth="2"
          />
          {j ? (
            <circle r="4" fill="#ffe1a0" />
          ) : (
            <path
              d="M-16 0A16 16 0 1 1 0 16 M-24 -8L-16 1L-7 -8"
              fill="none"
              stroke="#ffe1a0"
              strokeWidth="3"
            />
          )}
        </g>
      ))}
    </svg>
  );
}
function App() {
  const [s, set] = useState<Session>(),
    [page, go] = useState(-1),
    [busy, wait] = useState(false),
    [error, fail] = useState(""),
    [step, seek] = useState(5),
    [playing, play] = useState(false);
  const [pin, enter] = useState("");
  const i = s?.incident,
    pending = i?.rows[2].state.credit === "pending";
  useEffect(() => {
    let active = true;
    function sync() {
      if (busy) return;
      fetch("/api/session")
        .then((r) => {
          if (!r.ok) throw Error();
          return r.json();
        })
        .then((latest: Session) => {
          if (!active) return;
          if (i && latest.incident?.id !== i.id) {
            enter("");
            go(latest.incident ? 0 : -1);
            fail(
              "The session changed. Check the current case before continuing.",
            );
          }
          set(latest);
        })
        .catch(() => {
          if (active) fail("Console offline. Reload to reconnect.");
        });
    }
    if (!s) sync();
    window.addEventListener("focus", sync);
    return () => {
      active = false;
      window.removeEventListener("focus", sync);
    };
  }, [s, busy]);
  useEffect(() => {
    if (playing) {
      const t = setTimeout(() => {
        if (step < 5) seek(step + 1);
        else play(false);
      }, 780);
      return () => clearTimeout(t);
    }
  }, [step, playing]);
  function open(p: number) {
    go(p);
    window.scrollTo(0, 0);
  }
  function animate() {
    if (matchMedia("(prefers-reduced-motion: reduce)").matches) {
      seek(5);
      play(false);
    } else {
      seek(0);
      play(true);
    }
  }
  async function act(action: string, attack?: string) {
    if (!s || busy) return;
    wait(true);
    fail("");
    try {
      const r = await fetch("/api/command", {
        method: "POST",
        headers: { "Content-Type": "application/json", "X-CSRF": s.csrf },
        body: JSON.stringify({
          action,
          attack,
          passcode: ["approve", "decline"].includes(action) ? pin : "",
          plan: i?.rows[2].plan ?? "",
        }),
      });
      if (!r.ok) {
        const { detail } = await r.json().catch(() => ({}));
        if (r.status === 429)
          throw Error("Too many requests. Wait one minute.");
        throw Error(
          typeof detail === "string"
            ? detail
            : "Could not confirm the change. Reload to check the active case.",
        );
      }
      const next: Session = await r.json();
      if (
        action === "decline" &&
        (next.incident?.id !== i?.id ||
          next.incident?.rows[2].state.credit !== "declined" ||
          next.incident.closed)
      ) {
        throw Error("Decline not confirmed. Reload to check this case.");
      }
      set(next);
      enter("");
      if (action === "start" || action === "restart") {
        open(1);
        animate();
      }
      if (action === "reset") open(-1);
    } catch (e) {
      window.scrollTo(0, 0);
      fail(e instanceof Error ? e.message : "Connection failed");
    } finally {
      wait(false);
    }
  }
  const start = (
    <button
      className="primary"
      disabled={busy || !s}
      onClick={() => (i ? open(0) : act("start"))}
    >
      {i ? "Open incident" : "Start recall"}
      <ArrowRight size={18} />
    </button>
  );
  const scrub = (
    <div className="scrub">
      <button onClick={() => (playing ? play(false) : (seek(0), play(true)))}>
        <Play size={15} />
        {playing ? "Pause" : "Replay"}
      </button>
      <input
        aria-label="Replay stage"
        type="range"
        min="0"
        max="5"
        value={step}
        onChange={(e) => {
          play(false);
          seek(+e.target.value);
        }}
      />
      <strong>{step} / 5</strong>
    </div>
  );
  const header = (
    <header>
      <button className="brand" onClick={() => open(-1)}>
        <Orbit size={32} />
        Retract
      </button>
      <div className="flex items-center gap-3">
        <span className="badge">Replay mode</span>
        {page < 0 ? (
          <button onClick={() => open(0)}>
            Console <ArrowRight size={15} />
          </button>
        ) : (
          <button disabled={busy} onClick={() => act("reset")}>
            <RotateCcw size={15} />
            Reset
          </button>
        )}
      </div>
    </header>
  );
  const status = (
    <div role="status">
      {busy && <p className="message">Verifying local records…</p>}
      {error && (
        <p className="message">
          {error} <button onClick={() => location.reload()}>Reload</button>
        </p>
      )}
    </div>
  );
  if (page < 0)
    return (
      <main className="wrap">
        {header}
        {status}
        <section className="hero">
          <div>
            <div className="eyebrow">AI OUTPUT RECALL</div>
            <h1>
              One wrong fact.
              <br />
              <em>Every ripple.</em>
            </h1>
            <p>
              Trace where a faulty AI output travelled. Reverse what you can,
              flag what needs a person, and verify the fix.
            </p>
            <div className="actions">
              {start}
              <button onClick={() => open(8)}>
                <Play size={16} />
                Guided demo
              </button>
            </div>
          </div>
          <Signal />
        </section>
        <section className="strip">
          {[
            "Correct the rating",
            "Cancel the draft",
            "Review the shipment",
          ].map((x, j) => {
            const Icon = [Package, Factory, Truck][j];
            return (
              <article key={x}>
                <Icon />
                <div>
                  <small>
                    0{j + 1} &nbsp; {names[j]}
                  </small>
                  <strong>{x}</strong>
                </div>
              </article>
            );
          })}
        </section>
        <footer>
          Synthetic data only · No orders, payments or model calls
        </footer>
      </main>
    );
  return (
    <main className="wrap">
      {header}
      {status}
      <div className="workspace">
        <nav aria-label="Console">
          {pages.map((p, j) => {
            const Icon = icons[j];
            return (
              <button
                key={p}
                aria-current={page === j ? "page" : undefined}
                onClick={() => open(j)}
              >
                <Icon size={18} />
                {p}
                {j === 4 && pending ? " (1)" : ""}
              </button>
            );
          })}
        </nav>
        <motion.section
          key={page}
          initial={{ opacity: 0.5 }}
          animate={{ opacity: 1 }}
          className="content"
        >
          <div className="eyebrow">
            {i ? "CASE · " + i.id.slice(0, 10) : "REPLAY WORKSPACE"}
          </div>
          <h1>{pages[page]}</h1>
          <Suspense fallback={<p>Loading view…</p>}>
            {page === 8 ? (
              <div className="panel">
                <h2>The temperature recall</h2>
                <ol>
                  {[
                    "Issue a correction from 125°C to 85°C. The design needs 100°C.",
                    "Trace both branches. Check that the similar order still exists.",
                    "Inspect the two receipts. A dispatched shipment cannot be undone.",
                    "Approve a synthetic credit, then verify closure in the command centre.",
                  ].map((x, j) => (
                    <li key={x}>
                      <button
                        onClick={() =>
                          j === 0 && !i ? act("start") : open([0, 1, 3, 4][j])
                        }
                        disabled={busy || (!i && j > 0)}
                      >
                        Step {j + 1}
                      </button>
                      {x}
                    </li>
                  ))}
                </ol>
              </div>
            ) : page === 5 ? (
              <div className="panel">
                <Lab />
              </div>
            ) : !i ? (
              <div className="panel">
                <h2>No active recall</h2>
                <p>Start the temperature scenario to populate this view.</p>
                {start}
              </div>
            ) : (
              <>
                <div className="summary">
                  <div>
                    <small>COMPONENT SPECIFICATION</small>
                    <h2>Thermal limit · 125°C → 85°C</h2>
                  </div>
                  <span className="badge">{label(i)}</span>
                </div>
                {page === 0 && (
                  <>
                    <div className="cards">
                      {names.map((name, j) => (
                        <article className="panel" key={name}>
                          <small>{name}</small>
                          <h2>
                            {
                              [
                                "Rating revised",
                                "Draft " + i.rows[1].state.draft,
                                "Credit " + i.rows[2].state.credit,
                              ][j]
                            }
                          </h2>
                          <p>
                            {
                              [
                                "Design requires 100°C",
                                "Similar draft unchanged",
                                "Shipment dispatched",
                              ][j]
                            }
                          </p>
                        </article>
                      ))}
                    </div>
                    <div className="actions">
                      <button
                        className="primary"
                        onClick={() => open(pending ? 4 : 3)}
                      >
                        {pending ? "Review compensation" : "Inspect evidence"}
                      </button>
                      <button onClick={() => act("refresh")} disabled={busy}>
                        <RefreshCw size={15} />
                        Refresh
                      </button>{" "}
                      {!pending && (
                        <button disabled={busy} onClick={() => act("restart")}>
                          Start new recall
                        </button>
                      )}
                    </div>
                  </>
                )}
                {page === 1 && (
                  <div className="panel">
                    <Network incident={i} step={step} />
                    {scrub}
                    <button className="primary" onClick={() => open(4)}>
                      View approval <ArrowRight size={16} />
                    </button>
                  </div>
                )}
                {page === 2 && (
                  <div className="panel">
                    {scrub}
                    <ol>
                      {[
                        "Supplier revises the limit",
                        "Thermal check falls below threshold",
                        "Manufacturer cancels the draft and retains the other order",
                        "Logistics confirms dispatch",
                        "Credit " + i.rows[2].state.credit,
                      ].map((x, j) => (
                        <li key={x}>
                          {j < step ? "✓" : "○"} {x}
                        </li>
                      ))}
                    </ol>
                  </div>
                )}
                {page === 3 &&
                  i.rows.map((r, j) => (
                    <article className="panel" key={j}>
                      <h2>{names[j]}</h2>
                      <p>{r.outcome.replace("_", " ")}</p>
                      <details>
                        <summary>Local evidence</summary>
                        <pre>{JSON.stringify(r.state, null, 2)}</pre>
                      </details>
                      {r.receipts.map((a) => (
                        <details key={a.signature}>
                          <summary>
                            Signed receipt · {a.status} · revision {a.revision}
                          </summary>
                          <pre>{JSON.stringify(a, null, 2)}</pre>
                        </details>
                      ))}
                    </article>
                  ))}
                {page === 4 && (
                  <div className="panel">
                    <small>LOGISTICS · DEMO REVIEWER</small>
                    <h2>
                      {pending
                        ? "Issue a synthetic credit?"
                        : "Credit " + i.rows[2].state.credit}
                    </h2>
                    <p>
                      {pending
                        ? "Dispatch is irreversible. This approval records a credit in the simulation only. Declining leaves the case open."
                        : i.closed
                          ? "This case is complete. Start a new recall from the Command centre to test a different decision."
                          : "Decline recorded. The shipment remains dispatched and the case stays open for review."}
                    </p>
                    <code>Plan {i.rows[2].plan.slice(0, 16)}</code>
                    {pending && (
                      <label className="block my-5">
                        Reviewer passcode
                        <input
                          className="border rounded p-2 mx-2 max-w-full"
                          type="password"
                          autoComplete="off"
                          value={pin}
                          onChange={(e) => enter(e.target.value)}
                        />
                        <span className="block mt-2 text-sm">
                          Local demo login · review-85
                        </span>
                      </label>
                    )}
                    <div className="actions">
                      {pending ? (
                        <>
                          <button
                            className="primary"
                            disabled={busy}
                            onClick={() => act("approve")}
                          >
                            Approve credit
                          </button>
                          <button
                            disabled={busy}
                            onClick={() => act("decline")}
                          >
                            Decline
                          </button>
                        </>
                      ) : (
                        <button onClick={() => open(0)}>View outcome</button>
                      )}
                    </div>
                  </div>
                )}
                {page === 6 && (
                  <div className="panel">
                    <h2>Challenge the notice</h2>
                    <p>
                      Send a synthetic mutation or a duplicate to the
                      manufacturer. An acknowledged duplicate must produce no
                      new action.
                    </p>
                    <div className="actions">
                      {["forged", "replayed", "injected"].map((a) => (
                        <button
                          disabled={busy}
                          key={a}
                          onClick={() => act("attack", a)}
                        >
                          Test {a}
                        </button>
                      ))}
                    </div>
                    <ul>
                      {s?.attacks.map((a, j) => (
                        <li key={j}>
                          {a.kind} · HTTP {a.code} ·{" "}
                          {a.blocked ? "Blocked" : "Investigate"}
                        </li>
                      ))}
                    </ul>
                  </div>
                )}
                {page === 7 && (
                  <div className="panel">
                    <p>
                      Local events grouped by organisation · {i.events.length}{" "}
                      records
                    </p>
                    <code>View digest {i.commitment}</code>
                    {i.events.map((row, j) => (
                      <details key={j}>
                        <summary>
                          {row.org} · {eventName(row.event)}
                        </summary>
                        <pre>{JSON.stringify(row.event, null, 2)}</pre>
                      </details>
                    ))}
                  </div>
                )}
              </>
            )}
          </Suspense>
        </motion.section>
      </div>
    </main>
  );
}
createRoot(document.getElementById("root")!).render(
  <MotionConfig reducedMotion="user">
    <App />
  </MotionConfig>,
);
