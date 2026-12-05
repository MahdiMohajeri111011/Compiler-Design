<p align="center">
  <img src="assets/orbitlang.svg" width="140" alt="OrbitLang">
</p>

# OrbitLang

Lexical Analyzer (DFA) and LL(1) Predictive Syntax Analyzer in Python — **Mahdi Mohajeri**.

## Usage

```bash
python3 main.py lex examples/program.mhjr
python3 main.py parse examples/program.mhjr
python3 main.py parse examples/program.mhjr --trace
python3 main.py table
python3 main.py repl
python3 tests/run_tests.py
```

Or install the `orbit` CLI:

```bash
pip install -e .
orbit lex examples/program.mhjr
orbit parse examples/program.mhjr
```
