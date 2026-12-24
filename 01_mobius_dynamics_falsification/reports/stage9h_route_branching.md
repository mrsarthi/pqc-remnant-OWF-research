# Stage 9H — State-driven multi-route branching

Status: initial scope implemented and validated.

The particle state is `(v, side, decay)`. The public graph supplies all outgoing
routes from the current vertex. Each edge creates a child, whose decay becomes
`d+c(e)` and whose Möbius side flips exactly when the edge crosses the boundary.
Pruning retains children with `decay < D`. The update order is route generation,
movement/orientation update, passive collision stage, decay update, pruning.

The initial scope contains the Möbius graph and simple cyclic control, two
initial particles, degrees 2 and 4, explicit branching, and exact
`state -> multiplicity` aggregation. No ancestry identifiers, randomness,
hashing, noise, or new collision rule is used.

Run `python -m mobius_crypto_experiment.route_branching_cli`. Results are in
`data/route_branching.json`. Explicit and aggregate populations are compared by
canonical particle multiplicity. The natural compact representation is a
dynamic program over `(vertex, orientation, decay)` states; its size is bounded
by the reachable state space and is not assumed polynomial in lambda.
