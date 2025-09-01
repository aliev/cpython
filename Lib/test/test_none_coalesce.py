import ast
import io
import sys
import tokenize
import unittest


class TestNoneCoalesce(unittest.TestCase):
    def eval(self, expr, globs=None, locs=None):
        return eval(expr, globs or {}, locs or {})

    def test_basic_semantics(self):
        self.assertEqual(self.eval('None ?? 0'), 0)
        self.assertEqual(self.eval('0 ?? 1'), 0)
        self.assertEqual(self.eval('False ?? True'), False)
        self.assertEqual(self.eval('[] ?? [1]'), [])

    def test_chaining_left_assoc(self):
        self.assertEqual(self.eval('None ?? None ?? 3'), 3)
        self.assertEqual(self.eval('None ?? 2 ?? 3'), 2)
        self.assertEqual(self.eval('1 ?? 2 ?? 3'), 1)

    def test_precedence_with_or_and(self):
        # or lower precedence than ??
        self.assertEqual(self.eval('False or None ?? 3'), 3)
        # and higher precedence than ??
        self.assertEqual(self.eval('None ?? True and 2'), 2)
        self.assertEqual(self.eval('1 ?? False and 2'), 1)

    def test_short_circuit_rhs_not_evaluated(self):
        self.assertEqual(self.eval('10 ?? (1/0)'), 10)

    def test_rhs_evaluated_only_when_needed(self):
        buf = io.StringIO()
        old = sys.stdout
        try:
            sys.stdout = buf
            self.eval('None ?? print("x")')
        finally:
            sys.stdout = old
        self.assertIn('x', buf.getvalue())

    def test_tokenize_exact_token(self):
        src = 'a ?? b\n'
        toks = list(tokenize.generate_tokens(io.StringIO(src).readline))
        ops = [t for t in toks if t.type == tokenize.OP]
        self.assertTrue(any(t.string == '??' for t in ops))

    def test_unparse_roundtrip(self):
        expr = 'a ?? b and c or d'
        tree = ast.parse(expr, mode='eval')
        out = ast.unparse(tree)
        # the unparser may insert parentheses depending on precedence
        self.assertIn('??', out)


if __name__ == '__main__':
    unittest.main()

