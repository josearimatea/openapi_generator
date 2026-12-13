"""
The precedence between the sources a node reads, said once for every LLM node.

Decided by the user on 13/Dec (PROBLEMS P31, PLANO step 6.5): no prompt said it,
and it lived only in the plan of the errata (step 3). It is one text, the same
in the Planner, the Patcher, the Reflector and the Validator, so the nodes never
disagree on which source wins. When the errata arrives (P28), it goes on top of
this same line.

Without it, a passage of a cited specification in the context could lead the
model to change what a rule says — as the example in a prompt led it to write
a `$` the rule did not have (P15).

Written with no braces: it is interpolated into the system templates as text.
"""

PRECEDENCE = """\
PRECEDENCE OF SOURCES — when two of them disagree, the higher one decides:
  1. the rules of the rules bank;
  2. the text of the specification being generated, then the specifications
     its clauses cite;
  3. the legacy YAML;
  4. conventions (the rule type guide, OpenAPI practice).
A passage that contradicts a rule does not change what is written, and a
review does not ask to change what a rule says because of it.
"""
