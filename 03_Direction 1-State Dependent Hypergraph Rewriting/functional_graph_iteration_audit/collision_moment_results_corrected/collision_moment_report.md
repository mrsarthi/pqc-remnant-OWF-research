# Higher-order collision-moment audit

{
  "n": 2,
  "ell": 2,
  "k": 4,
  "A_matrices_exhausted": 65536,
  "pairwise_independence_cases": {
    "disjoint": {
      "min_joint_output_count": 256,
      "max_joint_output_count": 256,
      "unique_joint_outputs": 256,
      "expected_count_per_joint_output": 256,
      "uniform_joint_distribution": true
    },
    "nested": {
      "min_joint_output_count": 256,
      "max_joint_output_count": 256,
      "unique_joint_outputs": 256,
      "expected_count_per_joint_output": 256,
      "uniform_joint_distribution": true
    },
    "overlap_incomparable": {
      "min_joint_output_count": 256,
      "max_joint_output_count": 256,
      "unique_joint_outputs": 256,
      "expected_count_per_joint_output": 256,
      "uniform_joint_distribution": true
    }
  },
  "xor_triple_parity_relation_holds_for_every_A": true,
  "xor_triple_distinct_output_tuples": 1024,
  "xor_triple_total_possible_tuples_if_independent": 4096,
  "xor_triple_max_frequency": 64,
  "xor_triple_min_positive_frequency": 64,
  "xor_triple_all_three_outputs_equal_count": 256,
  "xor_triple_all_equal_expected_count": 256
}

See the accompanying research report for the derivations, interpretations, and limitations.
