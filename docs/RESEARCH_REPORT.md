# Replay research report

**The hybrid reduced unnecessary rework but did not minimise misses.** Among 24,000 item evaluations S4 incorrectly cleared two affected items. S0 and S2 cleared none incorrectly. S4 proposed seven unnecessary reruns compared with 7,940 for S2, but required 5,218 reviews compared with 2,180. Counting deferred positives as missed gives S4 recall of 0.6692. Among these scenarios a policy that prioritises never clearing a changed decision could prefer S2, subject to rework capacity.

See the [table with paired intervals](../results/table.md), [chart](../results/comparison.svg) and [raw scenario counts](../results/raw.csv). Columns in the chart have independent scales. Reproduce from the root with Python 3.12 using `python experiments.py`. Rebuild the web client to refresh its bundled JSON.

## Design and limits

Freeze point 43f7e4a. Seeds 0–49 exercise invariants. Test seeds 1000–1199 each generate 24 items. Five repetitions resample replay noise on the same facts. The evaluator compares two structural interventions on the rating with alternate support and independent thresholds. The classifier sees observed reads, optional field lineage, five synthetic counterfactual results and a validity flag. It cannot access labels. S0 reruns everything. S1 selects observed reads. S2 selects matched fields and defers gaps. S3 defers unstable replay. S4 checks evidence and filters by field before accepting stable replay. Rework means unnecessary proposed actions, not actual monetary or compute cost. Missed means incorrectly cleared. Precision counts automatically selected items. Conservative recall includes affected deferrals in the denominator only.

A forged replay that hides change is a simplified attack. The verifier gets a perfect attack flag, an optimistic assumption. Hidden positive edges are marked unknown rather than confidently absent. Both assumptions favour explicit methods. Removing verification increased misses from 2 to 307. Removing fields reduced reviews to 4,530 and raised misses to 3. The paired 95% percentile interval for the latter difference includes zero. Bootstrap units are whole scenarios with all repetitions retained, 2,000 draws using seed 841. These intervals quantify simulation sampling only. No real-model performance is measured. Tokens and model cost were zero.

## Timing

Measured separately through the live three-service replay stack with timing.py. Five local start-to-first-aggregate-receipt observations in milliseconds were 200.83, 315.98, 153.16, 158.09 and 156.18. Median was 158.09 ms. Human delay is excluded. These timings do not compare S0–S4 over the network. Offline and recovery faults were tested separately, not sampled by the classifier. The simulation counts proposed effects independently and does not estimate real incidence rates or compensation success.
