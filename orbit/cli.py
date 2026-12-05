import sys

from orbit.grammar import build_orbit_grammar
from orbit.lexer import LexerError, tokenize
from orbit.parser import Parser, ParserError

def print_error(error, filename=None):
    if isinstance(error, LexerError):
        print(f"Lexical Error at line {error.line}, column {error.column}: {error.message}")
    elif isinstance(error, ParserError):
        print(f"Syntax Error at line {error.line}, column {error.column}: {error.message}")
    else:
        print(f"Orbit error: {error}")

    if filename is None:
        filename = "<repl>"

    if hasattr(error, "line") and hasattr(error, "column"):
        print(f"  --> {filename}:{error.line}:{error.column}")

def read_source_file(filename):
    with open(filename, "r", encoding="utf-8") as file:
        return file.read()

def lex_file(filename):
    code = read_source_file(filename)
    tokens = tokenize(code)

    for token in tokens:
        if token.type != "EOF":
            print(token)

def parse_file(filename, trace=False):
    code = read_source_file(filename)
    tokens = tokenize(code)

    grammar = build_orbit_grammar()
    parser = Parser(tokens, grammar=grammar)
    parser.parse(trace=trace)

    if trace:
        print(parser.format_trace())
        print()

    print("Accepted: برنامه از نظر نحوی معتبر است (Accepted)")

def show_tables():
    grammar = build_orbit_grammar()
    print(grammar.format_first_follow())
    print()
    print(grammar.format_ll1_table())

def repl():
    grammar = build_orbit_grammar()

    print("OrbitLang Lexer & LL(1) Parser REPL — Mahdi Mohajeri")
    print("Enter code to lex & parse. Type 'exit' or 'quit' to quit.")
    print("Commands: :lex <code>  |  :trace <code>  |  :table")

    while True:
        try:
            code = input(">>> ")

            if code.strip() in ("exit", "quit"):
                break

            if not code.strip():
                continue

            if code.strip() == ":table":
                show_tables()
                continue

            if code.startswith(":lex "):
                tokens = tokenize(code[5:])
                for token in tokens:
                    if token.type != "EOF":
                        print(token)
                continue

            trace = False
            source = code
            if code.startswith(":trace "):
                trace = True
                source = code[7:]

            tokens = tokenize(source)
            parser = Parser(tokens, grammar=grammar)
            parser.parse(trace=trace)

            if trace:
                print(parser.format_trace())

            print("Accepted: برنامه از نظر نحوی معتبر است (Accepted)")

        except (LexerError, ParserError) as error:
            print_error(error)

        except KeyboardInterrupt:
            print()
            break

        except EOFError:
            print()
            break

def print_usage():
    print("OrbitLang — Lexer (DFA) & Syntax Analyzer (LL(1))")
    print("Author: Mahdi Mohajeri")
    print()
    print("Usage:")
    print("  orbit lex <file.mhjr>")
    print("  orbit parse <file.mhjr> [--trace]")
    print("  orbit table")
    print("  orbit repl")

def main():
    args = sys.argv[1:]

    if not args:
        print_usage()
        return

    command = args[0]

    if command == "lex":
        if len(args) < 2:
            print("Usage: orbit lex <file.mhjr>")
            return

        filename = args[1]

        try:
            lex_file(filename)
        except LexerError as error:
            print_error(error, filename)
            sys.exit(1)
        except OSError as error:
            print(f"Orbit error: {error}")
            sys.exit(1)

    elif command in ("parse", "run"):
        if len(args) < 2:
            print("Usage: orbit parse <file.mhjr> [--trace]")
            return

        filename = args[1]
        trace = "--trace" in args[2:]

        try:
            parse_file(filename, trace=trace)
        except (LexerError, ParserError) as error:
            print_error(error, filename)
            sys.exit(1)
        except OSError as error:
            print(f"Orbit error: {error}")
            sys.exit(1)

    elif command == "table":
        show_tables()

    elif command == "repl":
        repl()

    elif command in ("help", "--help", "-h"):
        print_usage()

    elif command in ("version", "--version", "-v"):
        print("OrbitLang 0.1.0 — Lexer & LL(1) Parser (Mahdi Mohajeri)")

    else:
        print(f"Unknown command: {command}")
        print()
        print_usage()
        sys.exit(1)

if __name__ == "__main__":
    main()
