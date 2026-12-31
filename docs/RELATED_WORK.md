# Related work
Scope - targeted GitHub, arXiv and Google Patents searches for belief revision, truth maintenance, retraction propagation, agent lineage, downstream effects and saga compensation. This is a relevance screen, not patent clearance or evidence of priority.

## Closest systems
- [Retcon](https://github.com/mtrx28/retcon) stores alternative justifications in FalkorDB. Withdrawing a source can invalidate several agents’ plans while preserving independently supported ones. Sent payments enter a human correction queue. This already demonstrates the central recall story. Include independent support as a negative control. Retract asks what can be established when the graph cannot be shared.
- [MemTX](https://arxiv.org/abs/2607.23929) stages belief writes, gates external effects and repairs derived records and effects after withdrawal. Use its separation of prevention and repair. Our trial begins after publication across independent stores.
- [A2A-CaseVerify](https://arxiv.org/abs/2609.33914) checks ordered support for claims across preserved A2A events offline. A receipt signature alone cannot establish completeness. Test missing child evidence during live recovery.
- [Corollary](https://github.com/gabe-santana/corollary) propagates belief changes using explicit justifications. A dependency can survive a numerical change without flipping a decision, motivating counterfactual tests.
- [Agent Custody](https://github.com/svayatta/agent-custody) mediates tool calls and produces signed evidence. Our receipt concerns the result of recovery across a subtree, distinct from authorisation of an individual call.

## Patent literature
- [US5276775A](https://patents.google.com/patent/US5276775A) describes truth maintenance with dependency networks and constraint updates. Local invalidation has deep precedent.
- [US11874822B1](https://patents.google.com/patent/US11874822B1/en) discusses saga compensation and partial failures as background to transactional log processing. A later factual correction can reopen a successfully completed workflow. Compensation may require approval and cannot erase history.

No reviewed source established the whole proposed combination of federated recall, signed closure and a controlled comparison of impact strategies. This is a bounded search. Evaluate missed effects under incomplete visibility even if the hybrid loses.
