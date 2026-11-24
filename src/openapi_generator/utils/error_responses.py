"""
Which error responses of an operation the document carries, when the rules bank
declares more than one form (PROBLEMS P27).

A specification can state the error of an operation twice — once with no status
code (an OpenAPI `default` response) and once as `4xx`/`5xx` — and the rules
bank keeps every rule it found, leaving the choice to whoever writes the YAML.
The choice follows the convention openapi_analysis measures by (A.7 there):
in each case the document gets the item that counts as right.

    The bank declares, per operation or callback     The document carries
    only `default`                                   `default`
    `4XX` + `5XX` with the same value, no `default`  `4XX` + `5XX`
    `default` + `4XX` + `5XX`                        `default` (the ranges left out)
    `default` + one range                            `default` (the range left out)
    one range, no `default`                          the range, as the bank wrote it
    anything else (`4XX` != `5XX`, a code repeated,  everything, as the bank wrote it
      a `1XX`-`3XX` range)

Leaving a lone range out would leave the operation with no error response, and
writing it as `default` would change a code the bank declared; so it stays.
Without a `default` every case writes what the bank gave, so the values of
`4XX` and `5XX` decide nothing here (they matter to the measurement only).
Pure code, no model call: the same bank always gives the same choice.
"""

import re
from collections import defaultdict
from typing import Any, Dict, List

_DEFAULT = "DEFAULT"
_RANGES = ("4XX", "5XX")
_OTHER_RANGE = re.compile(r"^[1-3]XX$")


def select_error_responses(rules: List[Dict[str, Any]]) -> Dict[int, Dict[str, str]]:
    """Rule index → {"case", "reason"} for each response rule the document leaves out.

    Rules are grouped by their `openapi_object` (one operation's or one
    callback's `responses`); only `default`, `4XX` and `5XX` take part, and a
    group with any other range, or with a code given by more than one rule, is
    left as the bank wrote it.
    """
    groups: Dict[str, Dict[str, List[int]]] = defaultdict(lambda: defaultdict(list))
    for index, rule in enumerate(rules):
        if rule.get("rule_type") != "response":
            continue
        mapping = rule.get("openapi_mapping") or {}
        code = str(mapping.get("openapi_field") or "").strip().upper()
        if code == _DEFAULT or code in _RANGES or _OTHER_RANGE.match(code):
            groups[str(mapping.get("openapi_object") or "")][code].append(index)

    left_out: Dict[int, Dict[str, str]] = {}
    for address, codes in groups.items():
        if any(_OTHER_RANGE.match(code) for code in codes):
            continue
        if any(len(indices) > 1 for indices in codes.values()):
            continue
        if _DEFAULT not in codes:
            continue                      # ranges alone are written as the bank gave them
        ranges = [code for code in _RANGES if code in codes]
        if not ranges:
            continue
        if len(ranges) == 2:
            case = "default + 4XX + 5XX"
            reason = ("the operation keeps its default, which already covers every error; "
                      "the ranges are the other form of the same errors")
        else:
            case = f"default + {ranges[0]} only"
            reason = (f"the operation keeps its default; {ranges[0]} without "
                      f"{'5XX' if ranges[0] == '4XX' else '4XX'} covers part of the errors only")
        for code in ranges:
            left_out[codes[code][0]] = {"case": case, "reason": reason,
                                        "where": f"{address}.{code}"}
    return left_out


def error_response_report(left_out: Dict[int, Dict[str, str]]) -> List[str]:
    """One line per rule left out, for the document's generation block."""
    return [f"[rule {index}] {item['where']}: left out ({item['case']}) — {item['reason']}"
            for index, item in sorted(left_out.items())]
