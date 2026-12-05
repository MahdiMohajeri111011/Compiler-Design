import os
import sys

ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT_DIR not in sys.path:
    sys.path.insert(0, ROOT_DIR)

from orbit.lexer import LexerError, tokenize
from orbit.parser import Parser, ParserError
from orbit.grammar import build_orbit_grammar

TEST_CASES = [
    ("test_valid_basic.mhjr", "ACCEPT"),
    ("test_valid_if_while.mhjr", "ACCEPT"),
    ("test_valid_nested_expr.mhjr", "ACCEPT"),
    ("test_invalid_syntax_expr.mhjr", "SYNTAX_ERROR"),
    ("test_invalid_syntax_semi.mhjr", "SYNTAX_ERROR"),
    ("test_invalid_syntax_while.mhjr", "SYNTAX_ERROR"),
    ("test_invalid_lex_char.mhjr", "LEX_ERROR"),
    ("test_invalid_lex_num.mhjr", "LEX_ERROR"),
    ("test_invalid_lex_comment.mhjr", "LEX_ERROR"),
]

def run_all():
    tests_dir = os.path.dirname(os.path.abspath(__file__))
    grammar = build_orbit_grammar()
    passed = 0

    for filename, expected in TEST_CASES:
        filepath = os.path.join(tests_dir, filename)
        with open(filepath, "r", encoding="utf-8") as f:
            code = f.read()

        actual = None
        detail = ""

        try:
            tokens = tokenize(code)
            parser = Parser(tokens, grammar=grammar)
            parser.parse()
            actual = "ACCEPT"
            detail = "Accepted (برنامه از نظر نحوی معتبر است)"
        except LexerError as err:
            actual = "LEX_ERROR"
            detail = str(err)
        except ParserError as err:
            actual = "SYNTAX_ERROR"
            detail = str(err)

        ok = actual == expected
        status = "PASS" if ok else "FAIL"
        if ok:
            passed += 1

        print(f"[{status}] {filename}")
        print(f"       Expected: {expected} | Actual: {actual}")
        print(f"       Output  : {detail}")

    print("-" * 70)
    print(f"Summary: {passed}/{len(TEST_CASES)} tests passed.")
    return passed == len(TEST_CASES)

if __name__ == "__main__":
    success = run_all()
    sys.exit(0 if success else 1)
