from enum import Enum, auto

class State(Enum):
    START = auto()
    IN_ID = auto()
    IN_NUM = auto()
    IN_FLOAT = auto()
    IN_SLASH = auto()
    IN_LINE_COMMENT = auto()
    IN_BLOCK_COMMENT = auto()
    IN_BLOCK_COMMENT_STAR = auto()
    IN_ASSIGN = auto()
    IN_LT = auto()
    IN_GT = auto()
    IN_BANG = auto()

KEYWORDS = {
    "if": "IF",
    "else": "ELSE",
    "while": "WHILE",
    "for": "FOR",
    "return": "RETURN",
    "var": "VAR",
    "int": "INT",
    "print": "PRINT",
}

SINGLE_CHAR_TOKENS = {
    "+": "PLUS",
    "-": "MINUS",
    "*": "MUL",
    ";": "SEMI",
    ",": "COMMA",
    "(": "LPAREN",
    ")": "RPAREN",
    "{": "LBRACE",
    "}": "RBRACE",
}

class Token:
    def __init__(
        self,
        token_type,
        value,
        line,
        column,
    ):
        self.type = token_type
        self.value = value
        self.line = line
        self.column = column

    def as_tuple(self):
        return (self.type, self.value, self.line, self.column)

    def __eq__(self, other):
        if not isinstance(other, Token):
            return NotImplemented

        return (
            self.type == other.type
            and self.value == other.value
            and self.line == other.line
            and self.column == other.column
        )

    def __repr__(self):
        return (
            f"Token(type={self.type!r}, value={self.value!r}, "
            f"line={self.line!r}, column={self.column!r})"
        )

    def __str__(self):
        return f"[{self.type}, '{self.value}', line={self.line}, col={self.column}]"

class LexerError(Exception):
    def __init__(self, message, line, column):
        self.message = message
        self.line = line
        self.column = column
        super().__init__(f"Lexical Error at line {line}, column {column}: {message}")

class Lexer:
    def __init__(self, code):
        self.code = code
        self.length = len(code)
        self.position = 0
        self.line = 1
        self.column = 1
        self.tokens = []

    def _current(self):
        if self.position >= self.length:
            return None

        return self.code[self.position]

    def _peek(self, offset=1):
        index = self.position + offset

        if index >= self.length:
            return None

        return self.code[index]

    def _advance(self):
        char = self.code[self.position]
        self.position += 1

        if char == "\n":
            self.line += 1
            self.column = 1
        else:
            self.column += 1

        return char

    @staticmethod
    def _is_letter(char):
        return char is not None and (char.isalpha() or char == "_")

    @staticmethod
    def _is_digit(char):
        return char is not None and char.isdigit()

    @staticmethod
    def _is_whitespace(char):
        return char in (" ", "\t", "\n", "\r")

    def tokenize(self):
        self.tokens = []
        state = State.START

        lexeme = ""
        start_line = 1
        start_col = 1

        while True:
            char = self._current()

            if state == State.START:
                if char is None:
                    self.tokens.append(Token("EOF", "$", self.line, self.column))
                    break

                if self._is_whitespace(char):
                    self._advance()
                    continue

                start_line = self.line
                start_col = self.column

                if self._is_letter(char):
                    lexeme = self._advance()
                    state = State.IN_ID
                    continue

                if self._is_digit(char):
                    lexeme = self._advance()
                    state = State.IN_NUM
                    continue

                if char == "/":
                    self._advance()
                    state = State.IN_SLASH
                    continue

                if char == "=":
                    self._advance()
                    state = State.IN_ASSIGN
                    continue

                if char == "<":
                    self._advance()
                    state = State.IN_LT
                    continue

                if char == ">":
                    self._advance()
                    state = State.IN_GT
                    continue

                if char == "!":
                    self._advance()
                    state = State.IN_BANG
                    continue

                if char in SINGLE_CHAR_TOKENS:
                    symbol = self._advance()
                    self.tokens.append(
                        Token(
                            SINGLE_CHAR_TOKENS[symbol],
                            symbol,
                            start_line,
                            start_col,
                        )
                    )
                    continue

                raise LexerError(
                    f"Unexpected character '{char}'",
                    start_line,
                    start_col,
                )

            elif state == State.IN_ID:
                if self._is_letter(char) or self._is_digit(char):
                    lexeme += self._advance()
                else:
                    token_type = KEYWORDS.get(lexeme, "ID")
                    self.tokens.append(
                        Token(token_type, lexeme, start_line, start_col)
                    )
                    lexeme = ""
                    state = State.START

            elif state == State.IN_NUM:
                if self._is_digit(char):
                    lexeme += self._advance()
                elif char == ".":
                    if self._is_digit(self._peek()):
                        lexeme += self._advance()
                        state = State.IN_FLOAT
                    else:
                        lexeme += self._advance()
                        while self._is_letter(self._current()) or self._is_digit(self._current()):
                            lexeme += self._advance()
                        raise LexerError(
                            f"Invalid number '{lexeme}'",
                            start_line,
                            start_col,
                        )
                elif self._is_letter(char):
                    while self._is_letter(self._current()) or self._is_digit(self._current()):
                        lexeme += self._advance()
                    raise LexerError(
                        f"Invalid number '{lexeme}' (digits mixed with letters)",
                        start_line,
                        start_col,
                    )
                else:
                    self.tokens.append(
                        Token("NUM", lexeme, start_line, start_col)
                    )
                    lexeme = ""
                    state = State.START

            elif state == State.IN_FLOAT:
                if self._is_digit(char):
                    lexeme += self._advance()
                elif self._is_letter(char) or char == ".":
                    while (
                        self._is_letter(self._current())
                        or self._is_digit(self._current())
                        or self._current() == "."
                    ):
                        lexeme += self._advance()
                    raise LexerError(
                        f"Invalid number '{lexeme}'",
                        start_line,
                        start_col,
                    )
                else:
                    self.tokens.append(
                        Token("NUM", lexeme, start_line, start_col)
                    )
                    lexeme = ""
                    state = State.START

            elif state == State.IN_SLASH:
                if char == "/":
                    self._advance()
                    state = State.IN_LINE_COMMENT
                elif char == "*":
                    self._advance()
                    state = State.IN_BLOCK_COMMENT
                else:
                    self.tokens.append(
                        Token("DIV", "/", start_line, start_col)
                    )
                    state = State.START

            elif state == State.IN_LINE_COMMENT:
                if char is None:
                    state = State.START
                elif char == "\n":
                    self._advance()
                    state = State.START
                else:
                    self._advance()

            elif state == State.IN_BLOCK_COMMENT:
                if char is None:
                    raise LexerError(
                        "Unclosed multi-line comment",
                        start_line,
                        start_col,
                    )
                elif char == "*":
                    self._advance()
                    state = State.IN_BLOCK_COMMENT_STAR
                else:
                    self._advance()

            elif state == State.IN_BLOCK_COMMENT_STAR:
                if char is None:
                    raise LexerError(
                        "Unclosed multi-line comment",
                        start_line,
                        start_col,
                    )
                elif char == "/":
                    self._advance()
                    state = State.START
                elif char == "*":
                    self._advance()
                else:
                    self._advance()
                    state = State.IN_BLOCK_COMMENT

            elif state == State.IN_ASSIGN:
                if char == "=":
                    self._advance()
                    self.tokens.append(
                        Token("EQ", "==", start_line, start_col)
                    )
                else:
                    self.tokens.append(
                        Token("ASSIGN", "=", start_line, start_col)
                    )
                state = State.START

            elif state == State.IN_LT:
                if char == "=":
                    self._advance()
                    self.tokens.append(
                        Token("LE", "<=", start_line, start_col)
                    )
                else:
                    self.tokens.append(
                        Token("LT", "<", start_line, start_col)
                    )
                state = State.START

            elif state == State.IN_GT:
                if char == "=":
                    self._advance()
                    self.tokens.append(
                        Token("GE", ">=", start_line, start_col)
                    )
                else:
                    self.tokens.append(
                        Token("GT", ">", start_line, start_col)
                    )
                state = State.START

            elif state == State.IN_BANG:
                if char == "=":
                    self._advance()
                    self.tokens.append(
                        Token("NE", "!=", start_line, start_col)
                    )
                    state = State.START
                else:
                    raise LexerError(
                        "Unexpected character '!' (did you mean '!='?)",
                        start_line,
                        start_col,
                    )

        return self.tokens

def tokenize(code):
    lexer = Lexer(code)
    return lexer.tokenize()
