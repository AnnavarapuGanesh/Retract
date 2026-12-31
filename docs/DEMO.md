# Three-minute replay

**0:00–0:30** Open the landing page. A supplier published a 125°C rating. The design requires 100°C. Ask what happened after other organisations trusted the old number. Start recall.

**0:30–1:05** Follow the corrected 85°C limit through the propagation view. Use the slider and list. Two paths converge on the same draft. In Evidence, show the cancelled draft and the similar order that remains a draft. The independent dispatched lot cannot be withdrawn.

**1:05–1:40** Open Attack lab. Test a forgery, a duplicate and an injected change. A duplicate can return HTTP 200 without another effect. In Approvals enter the local reviewer code review-85 and approve the simulated credit. The physical dispatch remains in the record.

**1:40–2:15** Open the command centre and Evidence. Inspect the signed compensated receipt and the parent's aggregate recomputation. Show the case events in Audit log. No real payments or hosted inference occurred.

**2:15–3:00** Compare S2 and S4 in Experiments. Explain the two misses, review burden and synthetic assumptions. Reset, start again and decline if time allows. The case stays escalated.

# Interview prompts

- Why a signed route? Relays append evidence without authority to edit the issuer statement. Signatures authenticate claims but cannot prove a peer reported every dependency.
- Why an outbox? A database commit and network delivery cannot be atomic. Transactional intent, durable retries, identity checks and idempotent effects handle duplicate delivery.
- Why not rerun all? It avoids missed candidates in this simulator while spending effort on unrelated work. Partial lineage can hide effects. Explicit uncertainty is safer than a confident negative.
- Why require approval? Compensation creates a new action. It cannot erase dispatch. Bind approval to the plan, lock the row and independently check the stored result.
- What does replay prove? It exercises transport and policy on controlled inputs. It provides no evidence of hosted model accuracy. The experiment isolates classification from network delivery.
- What could go wrong in production? Dishonest peers, missing edges, rollback of a whole local log, uncertain approvals and a single-host outage. External audit anchors, key rotation, access control and restore drills matter before real use.
