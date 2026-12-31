# Proposed AWS deployment — approval required

No resources, public URL, account inspection or DNS changes have been made. This is a planning estimate for a gated replay prototype in US East (N. Virginia), in USD before tax. Prices checked 31 December 2026. No free plan, credits or discounts assumed. Account eligibility, region, limits and credit expiry remain unknown. After approval, inspect plan and credit expiry with a temporary role before any spend. Reprice if necessary and seek renewed approval for material changes.

## Monthly comparison

|Item|Lightsail|EC2 alternative|
|---|---:|---:|
|Linux, 2 vCPU and 2 GB RAM|$12 bundle|$15.26 for t3.small at $0.0209 × 730 hours|
|Public IPv4|Included while attached|$3.65 at $0.005/hour|
|Storage|60 GB SSD included|30 GB gp3 at $0.08/GB = $2.40|
|Snapshot allowance, 20 GB billed|$1.00|$1.00 assuming $0.05/GB|
|Modest transfer, e.g. 10 GB out|Included within 3 TB bundle|$0 assuming available share of 100 GB account allowance|
|Monitoring-only budget|$0|$0|
|**Estimated total**|**$13.00**|**$22.31**|

Sources: [Lightsail bundles and snapshots](https://aws.amazon.com/lightsail/pricing/), [T3 prices](https://aws.amazon.com/ec2/instance-types/t3/), [IPv4](https://aws.amazon.com/vpc/pricing/), [EBS](https://aws.amazon.com/ebs/pricing/), [EC2 transfer](https://aws.amazon.com/ec2/pricing/on-demand/), [Budgets](https://aws.amazon.com/aws-cost-management/aws-budgets/pricing/).

A 60 GB billable snapshot footprint would raise Lightsail to $15. Multiple snapshots, detached addresses, extra traffic, taxes, a domain purchase or a larger instance can exceed the target. Use an existing domain and existing DNS hosting at no incremental cost. No LLM calls. Build images off-host, limit database connections, rotate logs and measure memory on the instance. A 2 GB host is a sizing hypothesis. If it fails, stop and replan. One machine is a shared failure domain.

## Proposed resources in order

1. One monthly account-wide AWS cost budget called retract-account-monthly, $15, actual cost email notifications at 50%, 80% and 100%. Verify the recipient before continuing. Do not enable paid budget actions. Alerts can be delayed and cannot cap spending.
2. One Lightsail Linux instance retract-replay in us-east-1a, proposed Ubuntu 24.04 blueprint and small_3_0 bundle. Check available bundle, public IPv4 inclusion, price and region before apply. Use an existing SSH key pair. Terraform depends on the budget. Create the budget separately first and confirm it.
3. One instance firewall configuration with TCP 22 restricted to a named admin IPv4 /32 and TCP 80/443 for Caddy. Database and application ports remain private.
4. One static IPv4 named retract-ip with one attachment. No idle allocation. One manual Lightsail snapshot at a time, rotated after a verified backup. Snapshot lifecycle is operational and outside Terraform.
5. A single A record on existing DNS pointing to the attached address. Hostname and DNS provider must be confirmed before changes. No new zone, NAT gateway, load balancer, managed database, registry or permanent IAM user. Use the existing short-lived least-privilege deployment role. Caddy manages the certificate locally.

## Before publishing

The local demo accepts only localhost and uses a shared synthetic reviewer passcode. Replace the demo authentication with individual identities and enforce per-organisation roles, set an exact HTTPS host and origin, restrict administrative paths, test against cross-tenant requests, isolate audit and backup access and set retention. Do not simply publish the current Compose stack. Review the final Terraform plan for unexpected resources, use encrypted state, deploy a pinned build and verify health, headers, rate limits, browser flow, snapshots and rollback. Change DNS only after prior checks. Revert the record and restore the last verified image or snapshot if smoke tests fail. Real-provider use needs separate explicit permission.

## Shutdown after a future authorised deployment

Export an encrypted backup, remove the specific DNS record, stop incoming traffic and remove any separately managed snapshots after verifying retention requirements. Review the destruction plan in the same state and region. Run `terraform -chdir=infra destroy` only for the approved stack and only after checking the resource list. Verify the address, instance, snapshots and other billed resources are gone. Stopping an instance alone does not reliably end charges. Review billing again after usage posts.

The exact deployment gate is **APPROVE DEPLOYMENT** for this plan only. Nothing in this document authorises a change.
