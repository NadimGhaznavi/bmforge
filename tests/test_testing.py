"""Evaluate the public test command with independent, disposable projects."""

import os
from pathlib import Path
import py_compile
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

RUNNER = Path(__file__).resolve().parents[1] / "components/templates/testing/test.py"
MODEL = """
[plans]
iteration = ["TC-1", "TC-2"]
regression = ["TC-1"]

[cases.TC-1]
goal = "UC-1"
level = "unit"
given = "Read a new account"
expect = "Balance is zero"
via = ["read"]

[cases.TC-2]
goal = "UC-2"
level = "integration"
given = "Request a withdrawal on an empty account"
expect = "Withdrawal refused and balance unchanged"
via = ["read", "withdraw"]

[procedures.read]
steps = "Read the balance of an empty account"
checks = ["test_account.Read.test_balance"]

[procedures.withdraw]
steps = "Request payment and inspect the refusal and balance"
checks = ["test_payment.Payment.test_refusal"]
"""
ACCOUNT = """
import unittest
from pathlib import Path
from account import Account

Path('imported').touch()

class Read(unittest.TestCase):
    def test_balance(self):
        with open('observations', 'a') as log:
            log.write('read\\n')
        with self.subTest(state='new'):
            self.assertEqual(Account().balance, 0)
"""
PAYMENT = """
import unittest
from account import Account

class Payment(unittest.TestCase):
    def test_refusal(self):
        with open('observations', 'a') as log:
            log.write('withdraw\\n')
        account = Account()
        before = account.balance
        self.assertFalse(account.withdraw(5))
        self.assertEqual(account.balance, before)
"""
APPLICATION = """
class Account:
    balance = 0
    def withdraw(self, amount):
        if amount > self.balance:
            return False
        self.balance -= amount
        return True
"""


class TestCommandTests(unittest.TestCase):
    def setUp(self):
        temporary = TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        self.tests = self.root / "tests"
        self.tests.mkdir()
        self.model = self.tests / "model.toml"
        self.model.write_text(MODEL)
        self.application = self.root / "account.py"
        self.application.write_text(APPLICATION)
        (self.tests / "test_account.py").write_text(ACCOUNT)
        self.payment = self.tests / "test_payment.py"
        self.payment.write_text(PAYMENT)
        self.log = self.root / "observations"

    def check_command(self, *args, code=0):
        run = subprocess.run([sys.executable, "-B", RUNNER, *args], cwd=self.root,
                             text=True, capture_output=True, timeout=15)
        self.assertEqual(run.returncode, code, run.stdout + run.stderr)
        return run.stdout

    def test_preview_and_invalid_requests_do_not_import_tests(self):
        preview = self.check_command("--list", "--plan", "iteration")
        self.assertIn("TC-2 UC-2 integration", preview)
        self.assertIn("Withdrawal refused and balance unchanged", preview)
        self.assertIn("test_payment.Payment.test_refusal", preview)
        for args in (("--plan", "missing"), ("--case", "TC-3"), ("--use-case", ""),
                     ("--system",), ("--regression", "--unit")):
            with self.subTest(args=args):
                self.check_command(*args, code=2)
        for old, new in (('["TC-1"]', '[]'), ('["TC-1"]', '["missing"]'),
                         ('["read"]', '["unknown"]'), ('["read"]', '["read", "read"]'),
                         ('"unit"', '"unt"'), ('"Balance is zero"', '""'),
                         ('test_account.Read.test_balance', 'test_account.*'),
                         ('steps =', 'manual ='), ('steps =', 'missing =')):
            with self.subTest(new=new):
                self.model.write_text(MODEL.replace(old, new))
                self.check_command(code=2)
        self.assertFalse((self.root / "imported").exists())

    def test_shared_methods_run_once(self):
        output = self.check_command("--plan", "iteration")
        self.assertEqual(self.log.read_text().splitlines(), ["read", "withdraw"])
        self.assertIn("PASS     TC-1  UC-1  via read", output)
        self.assertIn("PASS     TC-2  UC-2  via read, withdraw", output)

    def test_selection_is_explicit_and_reports_revision(self):
        subprocess.run(["git", "init", "-q"], cwd=self.root, check=True)
        for args in (("--case", "TC-1"), ("--use-case", "UC-1"), ("--unit",), ("--regression",)):
            with self.subTest(args=args):
                self.log.write_text("")
                output = self.check_command(*args)
                self.assertIn("working changes", output)
                self.assertIn(sys.version.split()[0], output)
                self.assertIn("TC-1", output)
                self.assertNotIn("TC-2", output)
                self.assertEqual(self.log.read_text().splitlines(), ["read"])
        output = self.check_command("--integration")
        self.assertIn("TC-2", output)
        self.assertNotIn("TC-1", output)

    def test_missing_and_skipped_evidence(self):
        for name, module in (
            ("missing method", PAYMENT.replace("test_refusal", "renamed")),
            ("skipped module", "import unittest\nraise unittest.SkipTest('missing fixture')"),
            ("skipped method", PAYMENT + "        self.skipTest('offline')"),
            ("skipped subtest", PAYMENT + "        with self.subTest(key=1): self.skipTest('offline')"),
            ("expected failure", PAYMENT.replace("    def test", "    @unittest.expectedFailure\n    def test")
             + "        self.fail('known')"),
        ):
            self.payment.write_text(module)
            for args in (("--plan", "iteration"), ()):
                with self.subTest(fault=name, args=args):
                    output = self.check_command(*args, code=2)
                    self.assertIn("PASS     TC-1", output)
                    self.assertIn("BLOCKED  TC-2", output)
                    self.assertIn("test_payment.Payment.test_refusal", output)

    def test_manual_work_cannot_pass(self):
        self.model.write_text(MODEL.split("[procedures.withdraw]")[0] +
                              '[procedures.withdraw]\nmanual = "Inspect the receipt"')
        output = self.check_command("--case", "TC-2", code=2)
        self.assertIn("NOT RUN  TC-2", output)
        self.assertIn("Execution: INCOMPLETE", output)
        self.assertIn("Inspect the receipt", output)
        self.assertEqual(self.log.read_text().splitlines(), ["read"])

    def test_failure_and_repair(self):
        # Prime a valid timestamp cache, then introduce an equal-size fault
        # within the same timestamp. Python's -B alone still reads that cache.
        timestamp = self.application.stat().st_mtime
        cache = self.root / "__pycache__" / f"account.{sys.implementation.cache_tag}.pyc"
        py_compile.compile(str(self.application), cfile=str(cache), doraise=True,
                           invalidation_mode=py_compile.PycInvalidationMode.TIMESTAMP)
        self.application.write_text(APPLICATION.replace("balance = 0", "balance = 1"))
        os.utime(self.application, (timestamp, timestamp))
        output = self.check_command("--plan", "iteration", code=1)
        self.assertIn("FAIL     TC-1", output)
        self.assertIn("FAIL     TC-2", output)
        self.assertIn("test_account.Read.test_balance", output)
        self.application.write_text(APPLICATION)
        self.assertIn("2 PASS", self.check_command("--plan", "iteration"))
        self.assertEqual(self.model.read_text(), MODEL)
        self.assertTrue(cache.exists())

    def test_full_discovery_keeps_unmapped_tests(self):
        self.payment.write_text(PAYMENT + "    def test_existing(self): self.fail('regression')")
        self.assertIn("2 PASS", self.check_command("--plan", "iteration"))
        output = self.check_command(code=1)
        self.assertIn("test_payment.Payment.test_existing", output)
        self.assertIn("1 outside the model", output)
        self.assertIn("Execution: FAIL", output)
