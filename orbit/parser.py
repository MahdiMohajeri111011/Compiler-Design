from orbit.grammar import EPSILON, EOF, build_orbit_grammar
from orbit.lexer import tokenize

EXPECTED_HINTS = {
    "Program": "a valid statement (یک دستور معتبر)",
    "StmtList": "a statement or '}' (یک دستور یا بستن بلوک)",
    "Stmt": "a statement (یک دستور: تعریف متغیر، انتساب، if، while، print یا بلوک)",
    "DeclStmt": "a variable declaration (تعریف متغیر)",
    "Type": "'var' or 'int' (نوع متغیر)",
    "DeclInit": "'=' or ';' (مقداردهی یا سمی‌کالن)",
    "AssignStmt": "an assignment statement (دستور انتساب)",
    "IfStmt": "an 'if' statement (دستور شرطی if)",
    "ElsePart": "'else' or next statement (بخش else یا دستور بعدی)",
    "ElseBody": "'{' or 'if' (بلوک یا if)",
    "WhileStmt": "a 'while' loop (حلقه while)",
    "PrintStmt": "a 'print' statement (دستور print)",
    "Block": "a block starting with '{' (بلوک محصور در آکولاد)",
    "Condition": "a comparison condition (عبارت شرطی)",
    "RelOp": "a comparison operator (<, >, <=, >=, ==, !=) (عملگر مقایسه‌ای)",
    "Expr": "an expression (یک عبارت)",
    "ExprPrime": "'+', '-', comparison operator, ')' or ';' (ادامه عبارت)",
    "Term": "an expression (یک عبارت)",
    "TermPrime": "'*', '/', '+', '-', comparison operator, ')' or ';' (ادامه عبارت)",
    "Factor": "an expression (یک عبارت: شناسه، عدد یا پرانتز)",
}

class ParserError(Exception):
    def __init__(self, message, line, column, token=None, expected=None):
        self.message = message
        self.line = line
        self.column = column
        self.token = token
        self.expected = expected or []
        super().__init__(f"Syntax Error at line {line}, column {column}: {message}")

class Parser:
    def __init__(self, tokens, grammar=None):
        self.tokens = tokens
        self.grammar = grammar if grammar is not None else build_orbit_grammar()
        self.position = 0
        self.trace_steps = []

    def current(self):
        if self.position >= len(self.tokens):
            return self.tokens[-1]

        return self.tokens[self.position]

    def advance(self):
        token = self.current()

        if token.type != EOF:
            self.position += 1

        return token

    def parse(self, trace=False):
        stack = [EOF, self.grammar.start_symbol]
        self.position = 0
        self.trace_steps = []

        while stack:
            top = stack[-1]
            lookahead = self.current()

            if top == EOF and lookahead.type == EOF:
                if trace:
                    self._record_step(stack, lookahead, "ACCEPT")
                stack.pop()
                return True

            if self.grammar.is_terminal(top):
                if top == lookahead.type:
                    if trace:
                        self._record_step(
                            stack,
                            lookahead,
                            f"MATCH {lookahead.type} ('{lookahead.value}')",
                        )
                    stack.pop()
                    self.advance()
                else:
                    raise ParserError(
                        f"Unexpected token '{lookahead.value}' ({lookahead.type}); "
                        f"expected {top}",
                        lookahead.line,
                        lookahead.column,
                        token=lookahead,
                        expected=[top],
                    )
                continue

            row = self.grammar.ll1_table.get(top, {})
            production = row.get(lookahead.type)

            if production is None:
                expected_tokens = sorted(row.keys())
                hint = EXPECTED_HINTS.get(top, f"valid {top}")
                raise ParserError(
                    f"Unexpected token '{lookahead.value}' ({lookahead.type}); "
                    f"expected {hint} [expected tokens: {', '.join(expected_tokens)}]",
                    lookahead.line,
                    lookahead.column,
                    token=lookahead,
                    expected=expected_tokens,
                )

            if trace:
                self._record_step(
                    stack,
                    lookahead,
                    self.grammar.format_production(top, production),
                )

            stack.pop()

            if production != (EPSILON,):
                for symbol in reversed(production):
                    stack.append(symbol)

        return True

    def _record_step(self, stack, lookahead, action):
        self.trace_steps.append(
            (
                " ".join(stack),
                f"{lookahead.type}('{lookahead.value}')",
                action,
            )
        )

    def format_trace(self):
        lines = []
        lines.append("=== LL(1) Parsing Trace ===")
        lines.append(f"{'Step':<5} | {'Stack':<38} | {'Lookahead':<16} | Action")
        lines.append("-" * 92)

        for idx, (stack_str, la_str, action) in enumerate(self.trace_steps, start=1):
            lines.append(f"{idx:<5} | {stack_str:<38} | {la_str:<16} | {action}")

        return "\n".join(lines)

def parse_program(code, trace=False):
    tokens = tokenize(code)
    parser = Parser(tokens)
    parser.parse(trace=trace)
    return parser
