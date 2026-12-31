# Threat model
Assume malicious visitors, compromised peers, duplicate delivery, worker crashes and hostile model output. Trust enrolment and local policy administration.
|Threat|Control|Adversarial check|
|---|---|---|
|Forgery or replay|Pinned issuer key, signed expiry, unique inbox|Swap issuer, tamper, retry concurrently|
|Peer hides a failure|Expected child set, revision checks, local verification|Omit receipt or replay old success|
|Instruction injection or SSRF|Data-only messages, fixed destinations, no redirects, role tool lists|Embed a URL and action in reason|
|Cross-session access|Scoped roles and storage, secure HttpOnly SameSite cookies, origin and CSRF checks|Swap tenant and approval IDs|
|Resource abuse|Body, rate, retry and budget ceilings|Concurrent reservations at limit|
|Audit edits|Restricted insert-only role, serialised hash chain|Attempt update and alter historical row in fixture|
|Privacy leakage|Evidence commitments, redacted logs, independent stores|Search outbound payloads for private sentinel|

Residual risks include omissions by dishonest peers, key compromise and privileged database rollback without an external anchor. A valid signature establishes authorship only. Quarantine inconsistent evidence and require review.
