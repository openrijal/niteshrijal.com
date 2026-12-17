"""The evidence parser must reject misleading TLC output even on an expected exit."""
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from verify import checker, validate, verify_config

# @spec JRN-004 JRN-007 JRN-008
SUMMARY = """3 states generated, 2 distinct states found, 0 states left on queue.
The depth of the complete state graph search is 2.
Finished in 00s at (2026-01-01 01:01:01)
"""
PASS = "Model checking completed. No error has been found.\n" + SUMMARY
TRACE = r"""Error: Invariant NotCurrent is violated.
Error: The behavior up to this point is:
State 1: <Initial predicate>
/\ phase = "waiting"

State 2: <Receive line 4, col 1 to line 5, col 10 of module Search>
/\ phase = "ready"

""" + SUMMARY


class Evidence(unittest.TestCase):
    def test_untrusted_jar_is_rejected_before_execution(self):
        with tempfile.TemporaryDirectory() as tmp:
            jar = Path(tmp, "wrong.jar")
            jar.write_bytes(b"not TLC")
            with patch.dict(os.environ, TLA2TOOLS=str(jar)), self.assertRaisesRegex(ValueError, "SHA-256"):
                checker(Path(tmp, "copy.jar"))

    def test_complete_baseline(self):
        validate(0, PASS, counts=(3, 2))
        for output in (PASS.replace("0 states", "1 states"), PASS.replace("2 distinct", "1 distinct"),
                       PASS.split("Finished")[0], SUMMARY, PASS + "Error: unexpected\n", PASS + SUMMARY):
            with self.subTest(output=output), self.assertRaises(ValueError):
                validate(0, output, counts=(3, 2))
        with self.assertRaises(ValueError):
            validate(1, PASS, counts=(3, 2))

    def test_requires_the_exact_violation_and_path(self):
        validate(12, TRACE, violation="NotCurrent", path="Receive")
        for code, output in ((0, PASS), (0, TRACE), (12, TRACE.replace("NotCurrent", "NotCurrentExtra")),
                             (12, TRACE.replace("Receive", "Edit")), (12, TRACE.replace("State 2", "State 3")),
                             (12, TRACE.replace('/\\ phase = "ready"', "")),
                             (12, "Error: evaluation failed\n" + TRACE), (12, TRACE + PASS),
                             (12, TRACE.split("State 1")[0] + SUMMARY)):
            with self.subTest(output=output), self.assertRaises(ValueError):
                validate(code, output, violation="NotCurrent", path="Receive")

    def test_work_witness_requires_the_right_alias(self):
        trace = TRACE.replace("NotCurrent", "NotWorkSlash").replace('phase = "ready"', 'legacy = "/work"')
        trace = trace.replace('phase = "waiting"', 'legacy = "/work"')
        with self.assertRaisesRegex(ValueError, "alias"):
            validate(12, trace, violation="NotWorkSlash", path="Receive")

    def test_no_missing_rules_or_disabled_deadlocks(self):
        cfg = 'INIT Init\nNEXT Next\nCONSTANT Fault = "none"\nINVARIANT Current\n'
        verify_config(cfg, ["Current"])
        for bad in (cfg.split("INVARIANT")[0], cfg + "CHECK_DEADLOCK FALSE\n",
                    cfg + "INVARIANT Other\n", cfg + "INVARIANT Current\n"):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                verify_config(bad, ["Current"])


if __name__ == "__main__":
    unittest.main()
