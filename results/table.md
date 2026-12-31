# Held-out replay results

Deterministic synthetic simulator. Five repeats of 200 scenarios with 24 items each. Zero hosted tokens and zero model cost.

|Strategy|Missed|Extra rework|Review|Affected deferred|Precision|Conservative recall|Misses minus S4, 95% paired interval|
|---|---:|---:|---:|---:|---:|---:|---:|
|S0|0|18380|0|0|0.2342|1.0|[-5, 0]|
|S1|515|12060|0|0|0.2974|0.9084|[408, 618]|
|S2|0|7940|2180|935|0.3711|0.8336|[-5, 0]|
|S3|368|10|2935|747|0.9978|0.8016|[285, 451]|
|S4|2|7|5218|1857|0.9981|0.6692|[0, 0]|
|S4-no-verifier|307|7|3748|1552|0.9981|0.6692|[230, 385]|
|S4-no-fields|3|10|4530|1112|0.9978|0.8016|[0, 3]|
