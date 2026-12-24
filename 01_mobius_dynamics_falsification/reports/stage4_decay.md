# Stage 4 — Decay variation campaign

Tested exponential, power-law, stretched-exponential, logistic, distinct amplitudes/rates, hidden-parameter variants, and collision-triggered rate changes. Public exponential decay has `t=-log(y/A)/k`; public power-law and stretched-exponential models are likewise monotone and invertible. Logistic evolution is invertible in the tested monotone regime.

Hidden amplitudes/rates create parameter ambiguity, not demonstrated hardness. Collision-triggered rates form finite recurrence driven by the already-simple collision history. Decimal precision was explicit (80 digits); transcendental values were not claimed exact. Data: `data/decay_campaign.json`.
