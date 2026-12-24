# Reproducibility note
# The experiment used:
#   - regular 6-in-12 constraints
#   - two planted colour classes
#   - degree-preserving edge switches
#   - random permutation of public vertex labels
#   - exact cardinality DPLL propagation
#
# Core propagation rules:
#   sum(e)>6 or sum(e)+unassigned<6 => conflict
#   sum(e)==6 => all remaining variables in e are 0
#   sum(e)+unassigned==6 => all remaining variables in e are 1
#
# The full exploratory implementation was run in the research notebook.
# The CSV records the confirmed runs used in the report.
