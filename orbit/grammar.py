EPSILON = "ε"
EOF = "EOF"

ORBIT_PRODUCTIONS = {
    "Program": [
        ("StmtList",),
    ],
    "StmtList": [
        ("Stmt", "StmtList"),
        (EPSILON,),
    ],
    "Stmt": [
        ("DeclStmt",),
        ("AssignStmt",),
        ("IfStmt",),
        ("WhileStmt",),
        ("PrintStmt",),
        ("Block",),
    ],
    "DeclStmt": [
        ("Type", "ID", "DeclInit", "SEMI"),
    ],
    "Type": [
        ("VAR",),
        ("INT",),
    ],
    "DeclInit": [
        ("ASSIGN", "Expr"),
        (EPSILON,),
    ],
    "AssignStmt": [
        ("ID", "ASSIGN", "Expr", "SEMI"),
    ],
    "IfStmt": [
        ("IF", "LPAREN", "Condition", "RPAREN", "Block", "ElsePart"),
    ],
    "ElsePart": [
        ("ELSE", "ElseBody"),
        (EPSILON,),
    ],
    "ElseBody": [
        ("Block",),
        ("IfStmt",),
    ],
    "WhileStmt": [
        ("WHILE", "LPAREN", "Condition", "RPAREN", "Block"),
    ],
    "PrintStmt": [
        ("PRINT", "LPAREN", "Expr", "RPAREN", "SEMI"),
    ],
    "Block": [
        ("LBRACE", "StmtList", "RBRACE"),
    ],
    "Condition": [
        ("Expr", "RelOp", "Expr"),
    ],
    "RelOp": [
        ("LT",),
        ("GT",),
        ("LE",),
        ("GE",),
        ("EQ",),
        ("NE",),
    ],
    "Expr": [
        ("Term", "ExprPrime"),
    ],
    "ExprPrime": [
        ("PLUS", "Term", "ExprPrime"),
        ("MINUS", "Term", "ExprPrime"),
        (EPSILON,),
    ],
    "Term": [
        ("Factor", "TermPrime"),
    ],
    "TermPrime": [
        ("MUL", "Factor", "TermPrime"),
        ("DIV", "Factor", "TermPrime"),
        (EPSILON,),
    ],
    "Factor": [
        ("LPAREN", "Expr", "RPAREN"),
        ("MINUS", "Factor"),
        ("ID",),
        ("NUM",),
    ],
}

class GrammarError(Exception):
    pass

class Grammar:
    def __init__(self, start_symbol, productions):
        self.start_symbol = start_symbol
        self.productions = productions

        self.non_terminals = list(productions.keys())
        self.non_terminal_set = set(self.non_terminals)
        self.terminals = self._collect_terminals()

        self.first = self._compute_first_sets()
        self.follow = self._compute_follow_sets()
        self.ll1_table = self._build_ll1_table()

    def _collect_terminals(self):
        found = set()

        for rhs_list in self.productions.values():
            for rhs in rhs_list:
                for symbol in rhs:
                    if symbol != EPSILON and symbol not in self.non_terminal_set:
                        found.add(symbol)

        return sorted(found)

    def is_non_terminal(self, symbol):
        return symbol in self.non_terminal_set

    def is_terminal(self, symbol):
        return symbol == EOF or (symbol != EPSILON and symbol not in self.non_terminal_set)

    def first_of_sequence(self, sequence, first_map=None):
        if first_map is None:
            first_map = self.first

        result = set()

        if not sequence or sequence == (EPSILON,):
            result.add(EPSILON)
            return result

        for symbol in sequence:
            if symbol == EPSILON:
                result.add(EPSILON)
                return result

            if symbol not in self.non_terminal_set:
                result.add(symbol)
                return result

            symbol_first = first_map[symbol]
            result.update(symbol_first - {EPSILON})

            if EPSILON not in symbol_first:
                return result

        result.add(EPSILON)
        return result

    def _compute_first_sets(self):
        first = {nt: set() for nt in self.non_terminals}
        changed = True

        while changed:
            changed = False

            for nt in self.non_terminals:
                for rhs in self.productions[nt]:
                    rhs_first = self.first_of_sequence(rhs, first)
                    before = len(first[nt])
                    first[nt].update(rhs_first)

                    if len(first[nt]) > before:
                        changed = True

        return first

    def _compute_follow_sets(self):
        follow = {nt: set() for nt in self.non_terminals}
        follow[self.start_symbol].add(EOF)

        changed = True

        while changed:
            changed = False

            for nt in self.non_terminals:
                for rhs in self.productions[nt]:
                    for index, symbol in enumerate(rhs):
                        if symbol not in self.non_terminal_set:
                            continue

                        beta = rhs[index + 1:]
                        first_beta = self.first_of_sequence(beta, self.first)

                        before = len(follow[symbol])
                        follow[symbol].update(first_beta - {EPSILON})

                        if EPSILON in first_beta:
                            follow[symbol].update(follow[nt])

                        if len(follow[symbol]) > before:
                            changed = True

        return follow

    def _build_ll1_table(self):
        table = {nt: {} for nt in self.non_terminals}

        for nt in self.non_terminals:
            for rhs in self.productions[nt]:
                first_rhs = self.first_of_sequence(rhs, self.first)

                for terminal in sorted(first_rhs - {EPSILON}):
                    if terminal in table[nt]:
                        existing = table[nt][terminal]
                        raise GrammarError(
                            f"LL(1) conflict at M[{nt}, {terminal}]: "
                            f"{existing} vs {rhs}"
                        )
                    table[nt][terminal] = rhs

                if EPSILON in first_rhs:
                    for terminal in sorted(self.follow[nt]):
                        if terminal in table[nt]:
                            existing = table[nt][terminal]
                            raise GrammarError(
                                f"LL(1) conflict at M[{nt}, {terminal}]: "
                                f"{existing} vs {rhs}"
                            )
                        table[nt][terminal] = rhs

        return table

    @staticmethod
    def format_production(nt, rhs):
        return f"{nt} -> {' '.join(rhs)}"

    def format_first_follow(self):
        lines = []
        lines.append("=== FIRST Sets ===")
        for nt in self.non_terminals:
            items = ", ".join(sorted(self.first[nt]))
            lines.append(f"FIRST({nt:<12}) = {{ {items} }}")

        lines.append("")
        lines.append("=== FOLLOW Sets ===")
        for nt in self.non_terminals:
            items = ", ".join(sorted(self.follow[nt]))
            lines.append(f"FOLLOW({nt:<11}) = {{ {items} }}")

        return "\n".join(lines)

    def format_ll1_table(self):
        lines = []
        lines.append("=== LL(1) Parsing Table (Non-Empty Entries) ===")
        lines.append(f"{'Non-Terminal':<14} | {'Lookahead':<10} | Production")
        lines.append("-" * 64)

        for nt in self.non_terminals:
            entries = self.ll1_table[nt]
            for terminal in sorted(entries.keys()):
                rhs = entries[terminal]
                prod_str = self.format_production(nt, rhs)
                lines.append(f"{nt:<14} | {terminal:<10} | {prod_str}")

        return "\n".join(lines)

def build_orbit_grammar():
    return Grammar("Program", ORBIT_PRODUCTIONS)
