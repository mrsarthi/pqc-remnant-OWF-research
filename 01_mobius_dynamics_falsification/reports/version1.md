# Version 1 — Hidden-state observations

The initial two-particle state is hidden while `N`, velocities, and transition rules are public. A 24-step observation window was tested for full state, longitudinal coordinates, collision indicator, collision times, and collision times plus survivor selection.

At `N=12`, 576 initial states produced 576 full observations, 144 longitudinal observations with four candidates each, and 24 collision signatures with 24 candidates each. Decay survivor selection added no information because the tested common-rate decay made the survivor rule constant.

Full observations are uniquely reversible. Partial observations are information-theoretically ambiguous rather than computationally hard. Data: `data/version1.json`.
