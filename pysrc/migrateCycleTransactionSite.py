"""Move each setCycleTransaction() call a thread makes at its start into the
module's end_of_elaboration() (migrate level 1).

A channel's setCycleTransaction() can create or drop its multicycle buffer, so it
asserts once the run has started (common/systemc/portBase.h). A model that
declares a port per beat from an SC_THREAD body now fails at time 0. This pass
finds every call in the project's user C++ (.cppm, .cpp, .h under the project
root, child project trees excluded) and sorts it by the function it sits in:

- a constructor (SC_CTOR included), before_end_of_elaboration() or
  end_of_elaboration(), or a setCycleTransaction() override that forwards the
  call: left alone;
- the start of a thread body, or of a member function whose one call is at the
  start of a thread body: moved with --write into the class's
  end_of_elaboration(), which is created when the file has none;
- anywhere else: reported as TODO_CYCLE_DECL_SITE, or as the advisory
  ADVISORY_CYCLE_DECL_SITE when it is in a function that nothing reaches,
  outside a legacy block pair the port steps will convert (the sweep's
  TODO_PORT files): no thread, method, sc_spawn() or start_of_simulation() registered
  in the project names it, directly or through the functions whose bodies
  name it in this file (by short name, so it over-approximates), and no lambda
  body, address-of (&f, &C::f) or bare argument names it. A call inside a
  lambda, in a legacy block pair, or in a file with a #define that registers
  a process is always a TODO. A helper that only end_of_elaboration() calls is
  the usual advisory. Advisories never block the stamp.

A thread is a member function that the one constructor of the same class, in
this file, registers with SC_THREAD or SC_CTHREAD: once, directly in the
constructor body (not inside a condition, loop, lambda or block), with no
preprocessor line between the body's '{' and the registration, and with no
dont_initialize() after it, and the constructor has no return, throw or goto
before the registration. Moved calls land in the order they run: threads in
registration order, then each thread's statements and helper calls in order.
"At the start" means only other such moves come
before it in the body. A movable call is a statement alone on its line,
`<member>->setCycleTransaction(<arg>);`, whose member is a plain identifier that
this file neither declares as a pointer nor assigns, and whose argument is
empty or a PORTTYPE_ literal. A call inside an #if, #ifdef or #ifndef region
(an include guard excepted) is reported. The pass creates end_of_elaboration()
only in a class whose bases are sc_module, blockBase or the generated
<class>Base (<class>Base<...> when parameterized), because the override does not chain to a base's.
It moves no call of a class that another class in the file derives from,
because the derived class's own end_of_elaboration() may not call the base's.

The pass is lexical. It blanks comments and literals, matches brackets, and
reads each brace block's head. It does not expand macros, resolve overloads or
templates, or see a class split across files, so a call whose site depends on
any of these is reported, never moved. A file it cannot parse (unbalanced
brackets) is reported whole.
"""

import os
import re
from dataclasses import dataclass, field

from pysrc.migrateCommon import _read, _write, _regions, isSkippedDir
from pysrc.migrateOrphans import legacyPortFiles


CYCLE_DECL_MOVE = "CYCLE_DECL_MOVE"
TODO_CYCLE_DECL_SITE = "TODO_CYCLE_DECL_SITE"
ADVISORY_CYCLE_DECL_SITE = "ADVISORY_CYCLE_DECL_SITE"

_CPP_EXTS = (".cppm", ".cpp", ".h")
_LEAVE = ("before_end_of_elaboration", "end_of_elaboration", "setCycleTransaction")
_CONTROL = ("if", "for", "while", "switch", "catch")
_CONTROL_BARE = ("else", "do", "try")
_QUALIFIERS = ("const", "override", "final", "noexcept")
_ARGS = ("", "PORTTYPE_IN", "PORTTYPE_OUT", "PORTTYPE_ANY")
_IDENT = re.compile(r"[A-Za-z_]\w*")
_CALL = re.compile(r"\bsetCycleTransaction\s*\(")
_MOVABLE_STMT = re.compile(r"(?:this\s*->\s*)?[A-Za-z_]\w*\s*->\s*setCycleTransaction\s*\(\s*"
                           r"(?:PORTTYPE_(?:IN|OUT|ANY))?\s*\)\s*;")
_PAIRS = {")": "(", "]": "[", "}": "{"}


@dataclass(frozen=True)
class ReportItem:
    kind: str
    location: str
    message: str


@dataclass
class CycleDeclSiteReport:
    projectName: str
    applied: list = field(default_factory=list)   # list[ReportItem]
    manual: list = field(default_factory=list)    # list[ReportItem]
    advisories: list = field(default_factory=list)   # list[ReportItem]; never unclean

    @property
    def clean(self):
        return not self.manual


class _ParseError(Exception):
    pass


def _codeOnly(text):
    """`text` with comments and string and character literals blanked to
    spaces, newlines kept, so offsets and line numbers still match."""
    out = list(text)
    i, n = 0, len(text)
    while i < n:
        c = text[i]
        two = text[i:i + 2]
        if two == "//":
            end = text.find("\n", i)
            end = n if end < 0 else end
        elif two == "/*":
            end = text.find("*/", i + 2)
            if end < 0:
                raise _ParseError("an unterminated /* comment")
            end += 2
        elif c == '"' and i > 0 and text[i - 1] == "R" and (i < 2 or not (text[i - 2].isalnum() or text[i - 2] == "_") or text[i - 3:i - 1] == "u8" or text[i - 2] in "LuU"):
            paren = text.find("(", i)
            if paren < 0:
                raise _ParseError("a raw string literal it cannot read")
            close = text.find(")" + text[i + 1:paren] + '"', paren)
            if close < 0:
                raise _ParseError("an unterminated raw string literal")
            end = close + len(text[i + 1:paren]) + 2
        elif c == '"' or (c == "'" and not _digitSeparator(text, i)):
            end = i + 1
            while end < n and text[end] != c:
                if text[end] == "\n":
                    raise _ParseError("an unterminated literal")
                end += 2 if text[end] == "\\" else 1
            end = min(end + 1, n)
        else:
            i += 1
            continue
        for j in range(i, end):
            if not out[j].isspace():
                out[j] = " "
        i = end
    return "".join(out)


def _digitSeparator(text, i):
    """True when the ' at i separates digits of a number, as in 1'000."""
    j = i
    while j > 0 and (text[j - 1].isalnum() or text[j - 1] == "_"):
        j -= 1
    return j < i and text[j].isdigit()


def _matchBrackets(code):
    """Map each bracket offset to its partner's; raise on a mismatch."""
    match = {}
    stack = []
    for i, c in enumerate(code):
        if c in "([{":
            stack.append(i)
        elif c in ")]}":
            if not stack or code[stack[-1]] != _PAIRS[c]:
                raise _ParseError(f"an unmatched '{c}' at offset {i}")
            o = stack.pop()
            match[o] = i
            match[i] = o
    if stack:
        raise _ParseError(f"an unclosed '{code[stack[-1]]}'")
    return match


def _back(code, i):
    """Offset of the last non-space character at or before i, or -1."""
    while i >= 0 and code[i].isspace():
        i -= 1
    return i


def _fwd(code, i):
    while i < len(code) and code[i].isspace():
        i += 1
    return i


def _wordBefore(code, i, chars=r"[\w:~]"):
    """(word, start) of the run of name characters ending at i."""
    j = i
    while j >= 0 and re.match(chars, code[j]):
        j -= 1
    return code[j + 1:i + 1], j + 1


@dataclass(frozen=True)
class _Head:
    kind: str           # function, control, lambda, class, other
    name: str = ""      # function name as written (maybe X::f), or class name
    namePos: int = -1


def _classify(code, match, o):
    """Read the head of the brace block that opens at o."""
    j = _back(code, o - 1)
    while j >= 0 and (code[j].isalnum() or code[j] == "_"):
        word, start = _wordBefore(code, j, r"\w")
        if word not in _QUALIFIERS:
            break
        j = _back(code, start - 1)
    if j < 0:
        return _Head("other")
    if code[j] == "]":
        return _Head("lambda")
    if code[j] == ")":
        return _classifyParen(code, match, j)
    if code[j] == ">":
        return _classifyStatementHead(code, o)      # a template base or class
    if code[j].isalnum() or code[j] == "_":
        word, _ = _wordBefore(code, j, r"\w")
        if word in _CONTROL_BARE:
            return _Head("control")
        if word == "mutable":
            return _Head("lambda")
        return _classifyStatementHead(code, o)
    return _Head("other")


def _classifyParen(code, match, j):
    """Head ending in ')': a control statement, a lambda, a function, or a
    constructor whose initializer list precedes the brace."""
    while True:
        p = _back(code, match[j] - 1)
        if p < 0:
            return _Head("other")
        if code[p] == "]":
            return _Head("lambda")
        name, start = _wordBefore(code, p)
        if not name or name.startswith("::"):
            return _Head("other")
        if name in _CONTROL:
            return _Head("control")
        if name == "SC_MODULE":
            inner = code[match[j] + 1:j].strip()
            return _Head("class", inner, match[j] + 1)
        if name == "SC_CTOR":
            # A constructor: name the function after its class.
            return _Head("function", code[match[j] + 1:j].strip(), _fwd(code, match[j] + 1))
        q = _back(code, start - 1)
        label = q >= 0 and code[q] == ":" and _wordBefore(code, _back(code, q - 1), r"\w")[0] in (
            "public", "protected", "private")
        if not label and (q >= 0 and code[q] == "," or (q >= 0 and code[q] == ":" and (q == 0 or code[q - 1] != ":"))):
            # An initializer list: walk back to the item before, and from the
            # ':' to the constructor's parameter list.
            j = _back(code, q - 1)
            if j >= 0 and code[j] == "}":
                j = _back(code, match[j] - 1)
                name, start = _wordBefore(code, j)
                j = _back(code, start - 1)
                if j >= 0 and code[j] == ",":
                    j = _back(code, j - 1)
                elif j >= 0 and code[j] == ":":
                    j = _back(code, j - 1)
            if j < 0 or code[j] != ")":
                return _Head("other")
            continue
        return _Head("function", name, start)


def _classifyStatementHead(code, o):
    i = o - 1
    while i >= 0 and code[i] not in ";{}":
        i -= 1
    head = code[i + 1:o]
    m = re.search(r"\bSC_MODULE\s*\(\s*([A-Za-z_]\w*)\s*\)", head)
    if m:
        return _Head("class", m.group(1), i + 1 + m.start(1))
    found = list(re.finditer(r"\b(?:class|struct|union)\b", head))
    if found:
        start = found[-1].end()
        m = _className(head[start:])
        if m is not None:
            return _Head("class", m.group(), i + 1 + start + m.start())
    return _Head("other")


_NOT_CLASS_NAMES = ("final", "alignas", "__attribute__", "__declspec")


def _className(decl):
    """The class name in the text after class/struct/union: the last name
    before a base clause, past attributes ([[...]], alignas(...),
    __attribute__((...))), an export macro (class A2C_API blk) and a
    specialization's template arguments. A match object, or None."""
    depth, cut, blank = 0, len(decl), list(decl)
    for k, c in enumerate(decl):
        if c in "([<":
            depth += 1
        if depth:
            blank[k] = " "
        if c in ")]>":
            depth -= 1
        elif c == ":" and not depth and decl[k + 1:k + 2] != ":" and decl[k - 1:k] != ":":
            cut = k
            break
    names = [m for m in _IDENT.finditer("".join(blank)[:cut]) if m.group() not in _NOT_CLASS_NAMES]
    return names[-1] if names else None


class _File:
    """One parsed C++ file: its text, code-only text, brace blocks and heads."""

    def __init__(self, text):
        self.text = text
        self.directives, self.conditional, self.code = _preprocessor(_codeOnly(text))
        self.match = _matchBrackets(self.code)
        self.lines = text.splitlines(keepends=True)
        self.lineStarts = []
        pos = 0
        for line in self.lines:
            self.lineStarts.append(pos)
            pos += len(line)
        self.blocks = sorted((o, c) for o, c in self.match.items()
                             if o < c and self.code[o] == "{")
        self.heads = {o: _classify(self.code, self.match, o) for o, _ in self.blocks}
        self.generated = [(r.begin, r.end) for r in _regions(text)]

    def lineOf(self, pos):
        lo, hi = 0, len(self.lineStarts) - 1
        while lo < hi:
            mid = (lo + hi + 1) // 2
            if self.lineStarts[mid] <= pos:
                lo = mid
            else:
                hi = mid - 1
        return lo

    def inGenerated(self, line):
        return any(b <= line <= e for b, e in self.generated)

    def enclosing(self, pos):
        """Brace blocks around pos, innermost first, as (open, close)."""
        return sorted(((o, c) for o, c in self.blocks if o < pos < c), reverse=True)

    def classOf(self, block, head):
        """Class name of a function block's head, or None for a free function
        or a class this pass cannot name."""
        if "::" in head.name:
            q = _back(self.code, head.namePos - 1)
            if q >= 0 and self.code[q] == ">":
                return None
            return head.name.rsplit("::", 1)[0].rsplit("::", 1)[-1] or None
        parents = self.enclosing(block[0])
        if parents and self.heads[parents[0][0]].kind == "class":
            return self.heads[parents[0][0]].name
        return None

    def classBlocks(self, name):
        return [(o, c) for o, c in self.blocks
                if self.heads[o].kind == "class" and self.heads[o].name == name]

    def functionBlocks(self, cls, fn):
        """Definitions of cls::fn in this file, in-class or out-of-class."""
        out = []
        for o, c in self.blocks:
            h = self.heads[o]
            if h.kind != "function":
                continue
            short = h.name.rsplit("::", 1)[-1]
            if short == fn and self.classOf((o, c), h) == cls:
                out.append((o, c))
        return out

    def constructors(self, cls):
        return [(o, c) for o, c in self.blocks
                if self.heads[o].kind == "function"
                and self.heads[o].name.rsplit("::", 1)[-1] == cls
                and self.classOf((o, c), self.heads[o]) == cls]

    def registered(self, fn):
        """Offsets of every SC_THREAD(fn) or SC_CTHREAD(fn, ...) in the file."""
        return [m for m in re.finditer(r"\bSC_C?THREAD\s*\(\s*" + re.escape(fn) + r"\s*[,)]", self.code)]


def _preprocessor(code):
    """(directive lines, lines inside an #if region, code with the directive
    lines blanked), lines 0-based. A directive continued with a backslash
    covers its continuation lines. An include guard, #ifndef X then #define X
    closed by the file's last directive, is not a region."""
    lines = code.split("\n")
    directives = []
    covered = set()
    i = 0
    while i < len(lines):
        if lines[i].lstrip().startswith("#"):
            directives.append(i)
            j = i
            covered.add(j)
            while lines[j].rstrip().endswith("\\") and j + 1 < len(lines):
                j += 1
                covered.add(j)
            i = j
        i += 1
    words = {i: lines[i].lstrip()[1:].split() for i in directives}
    guard = None
    if len(directives) >= 3:
        a, b, z = directives[0], directives[1], directives[-1]
        wa, wb, wz = words[a], words[b], words[z]
        if (len(wa) == 2 and wa[0] == "ifndef" and len(wb) >= 2 and wb[0] == "define"
                and wb[1] == wa[1] and wz and wz[0] == "endif"):
            guard = (a, z)
    conditional = set()
    stack = []
    for i in directives:
        w = words[i][0] if words[i] else ""
        if guard and i in guard:
            continue
        if w in ("if", "ifdef", "ifndef"):
            stack.append(i)
        elif w == "endif" and stack:
            conditional.update(range(stack.pop(), i + 1))
    for start in stack:
        conditional.update(range(start, len(lines)))
    blanked = "\n".join(" " * len(l) if i in covered else l for i, l in enumerate(lines))
    return covered, conditional, blanked


@dataclass
class _Call:
    line: int
    port: str
    stmtStart: int
    stmtEnd: int        # offset just past the ';'


def _readCall(f, m):
    """The port call at match m: a _Call when it is a movable statement, else a
    reason string. None when the match is a declaration or definition."""
    code = f.code
    k = _back(code, m.start() - 1)
    if k >= 1 and code[k - 1:k + 1] == "->":
        j = _back(code, k - 2)
        port, start = _wordBefore(code, j, r"\w")
        if not port or not _IDENT.fullmatch(port):
            return _expressionBefore(f, j), "the port is an expression, not a port member"
        p = _back(code, start - 1)
        if p >= 1 and code[p - 1:p + 1] == "->":
            this, tstart = _wordBefore(code, _back(code, p - 2), r"\w")
            if this != "this":
                return port, "the port is reached through another object"
            start = tstart
            p = _back(code, tstart - 1)
        if p >= 0 and code[p] not in ";{}:":
            if _braceless(f, start):
                return port, "it is the body of a braceless if, for, while, else or do"
            return port, "the call is part of a larger expression"
        if p >= 1 and code[p] == ":" and code[p - 1] == ":":
            return port, "the call is part of a larger expression"
        openParen = m.end() - 1
        closeParen = f.match[openParen]
        arg = code[openParen + 1:closeParen].strip()
        if arg not in _ARGS:
            return port, f"the argument '{arg}' is not empty or a PORTTYPE_ literal"
        semi = _fwd(code, closeParen + 1)
        if semi >= len(code) or code[semi] != ";":
            return port, "the call is part of a larger expression"
        line = f.lineOf(start)
        if f.lineOf(semi) != line:
            return port, "the statement spans lines"
        ls = f.lineStarts[line]
        le = ls + len(f.lines[line])
        if code[ls:start].strip() or code[semi + 1:le].strip():
            return port, "the statement shares its line with other code"
        rest = f.text[ls:start] + f.text[semi + 1:le]
        if "/*" in rest or "*/" in rest:
            return port, "a /* */ comment shares its line, and the pass moves whole lines"
        return _Call(line, port, start, semi + 1), None
    if k >= 0 and code[k] == ".":
        return None, "it is called on an object with '.', not on a port"
    if k >= 1 and code[k - 1:k + 1] == "::":
        return None, None
    if k >= 0 and (code[k].isalnum() or code[k] == "_" or code[k] in "&*>"):
        return None, None      # a declaration or definition of the method
    return None, "it is called without a port"


def _expressionBefore(f, j):
    """The source text of the port expression that ends at j, such as rd(p)."""
    end = j
    if j >= 0 and f.code[j] in ")]":
        j = _back(f.code, f.match[j] - 1)
    start = _wordBefore(f.code, j, r"[\w:.>-]")[1]
    return " ".join(f.text[start:end + 1].split())


def _bodyPrefixClean(f, body, stmtStart):
    """True when only movable setCycleTransaction statements come between the
    body's '{' and stmtStart."""
    prefix = f.code[body[0] + 1:stmtStart]
    return all(not l.strip() or _MOVABLE_STMT.fullmatch(l.strip())
               for l in prefix.split("\n"))


def _inLeaveFunction(f, pos):
    """True when pos is inside a function whose calls the pass leaves: a
    constructor, before_end_of_elaboration(), end_of_elaboration() or a
    forwarding setCycleTransaction()."""
    for b in f.enclosing(pos):
        h = f.heads[b[0]]
        if h.kind in ("lambda", "class"):
            return False
        if h.kind == "function":
            fn = h.name.rsplit("::", 1)[-1]
            cls = f.classOf(b, h)
            return fn in _LEAVE or (cls is not None and fn == cls)
    return False


def _fnBlockOf(f, pos):
    """The innermost function block around pos, or None when a lambda or class
    comes first."""
    for b in f.enclosing(pos):
        kind = f.heads[b[0]].kind
        if kind in ("lambda", "class"):
            return None
        if kind == "function":
            return b
    return None


def _threadReason(f, cls, fn):
    """None when fn is a thread of cls (module docstring), else why not."""
    ctors = f.constructors(cls)
    if not ctors:
        return f"the constructor of {cls} is not in this file, so {fn}() is not known to be a thread"
    if len(ctors) > 1:
        return f"{cls} has more than one constructor in this file"
    ctor = ctors[0]
    regs = [m for m in f.registered(fn) if ctor[0] < m.start() < ctor[1]]
    if not regs:
        return f"{fn}() is not registered as a thread in the constructor of {cls}"
    if len(regs) > 1:
        return f"{fn}() is registered more than once in the constructor of {cls}"
    reg = regs[0]
    if f.enclosing(reg.start())[0] != ctor:
        return f"{fn}() is registered inside a condition, loop, lambda or block of the constructor"
    if re.search(r"\b(?:return|throw|goto)\b", f.code[ctor[0] + 1:reg.start()]):
        return f"the constructor can return, throw or jump before it registers {fn}()"
    regLine = f.lineOf(reg.start())
    if any(f.lineOf(ctor[0]) <= i <= regLine for i in f.directives) or regLine in f.conditional:
        return f"a preprocessor line comes before the registration of {fn}()"
    # The partner of the registration's '(': the match ends at the ',' of
    # SC_CTHREAD(fn, clk.pos()) and at the ')' of SC_THREAD(fn).
    after = f.code[f.match[f.code.index("(", reg.start())] + 1:ctor[1]]
    nextReg = re.search(r"\bSC_(?:C?THREAD|METHOD)\s*\(", after)
    if re.search(r"\bdont_initialize\s*\(", after[:nextReg.start() if nextReg else len(after)]):
        return f"{fn}() is registered with dont_initialize(), so it does not start at time 0"
    return None


def _registration(f, cls, fn):
    """Offset of the registration of thread fn in the constructor of cls."""
    ctor = f.constructors(cls)[0]
    return [m for m in f.registered(fn) if ctor[0] < m.start() < ctor[1]][0].start()


def _portReason(f, port):
    """Why the port member may not be set when end_of_elaboration() runs, or
    None. A member this file declares as a pointer, dereferences with '*' or
    assigns may be set later, for example in start_of_simulation()."""
    p = re.escape(port)
    if re.search(r"\*\s*" + p + r"\b", f.code) or re.search(r"\b" + p + r"\s*=(?!=)", f.code):
        return "the port is a pointer or is assigned in this file, so it may not be set when end_of_elaboration() runs"
    return None


def _braceless(f, stmtStart):
    """True when the statement is the body of a braceless if, for, while, else
    or do."""
    p = _back(f.code, stmtStart - 1)
    if p >= 0 and f.code[p] == ")":
        word, _ = _wordBefore(f.code, _back(f.code, f.match[p] - 1), r"\w")
        return word in ("if", "for", "while")
    word, _ = _wordBefore(f.code, p, r"\w")
    return word in ("else", "do")


def _site(f, call):
    """Where call sits: ('leave',), ('todo', reason) or ('move', cls,
    functionBlock, threadBlock, offset in the thread), where the offset is the
    call's own or that of the helper call that reaches it."""
    blocks = f.enclosing(call.stmtStart)
    fnBlock = _fnBlockOf(f, call.stmtStart)
    if fnBlock is None:
        if blocks and f.heads[blocks[0][0]].kind == "lambda":
            return ("todo", "it is inside a lambda")
        return ("todo", "it is not inside a function this pass can read")
    head = f.heads[fnBlock[0]]
    fn = head.name.rsplit("::", 1)[-1]
    cls = f.classOf(fnBlock, head)
    if fn in _LEAVE or (cls is not None and fn == cls):
        return ("leave",)
    if fn == "start_of_simulation":
        return ("todo", "start_of_simulation() runs after elaboration")
    if f.inGenerated(call.line):
        return ("todo", "it is in a GENERATED_CODE region")
    if call.line in f.conditional:
        return ("todo", "it is inside an #if, #ifdef or #ifndef region")
    if blocks[0] != fnBlock:
        kind = f.heads[blocks[0][0]].kind
        return ("todo", "it is inside a condition or loop" if kind == "control"
                else "it is inside a nested block")
    if _braceless(f, call.stmtStart):
        return ("todo", "it is the body of a braceless if, for, while, else or do")
    if cls is None:
        return ("todo", f"{fn}() is not a member function of a class in this file")
    reason = _portReason(f, call.port)
    if reason:
        return ("todo", reason)
    if not _bodyPrefixClean(f, fnBlock, call.stmtStart):
        return ("todo", f"it is not at the start of {fn}(): other code runs before it")
    if f.registered(fn):
        reason = _threadReason(f, cls, fn)
        return ("todo", reason) if reason else ("move", cls, fnBlock, fnBlock, call.stmtStart)
    return _helperSite(f, cls, fn, fnBlock)


def _helperSite(f, cls, fn, fnBlock):
    """A member function that is not a thread qualifies when its one call is
    the first statement of a thread of the same class."""
    if len(f.functionBlocks(cls, fn)) != 1:
        return ("todo", f"{fn}() is defined more than once in this file")
    namePos = f.heads[fnBlock[0]].namePos + len(f.heads[fnBlock[0]].name) - len(fn)
    calls = []
    for m in re.finditer(r"\b" + re.escape(fn) + r"\b", f.code):
        if m.start() == namePos:
            continue
        inner = f.enclosing(m.start())
        if inner and f.heads[inner[0][0]].kind == "class":
            continue        # its declaration
        calls.append(m)
    if len(calls) != 1:
        if not calls:
            return ("todo", f"{fn}() is neither registered as a thread nor called in this file")
        return ("todo", f"it is in the helper {fn}(), which is called more than once")
    m = calls[0]
    stmt = re.compile(r"(?:this\s*->\s*)?" + re.escape(fn) + r"\s*\(\s*\)\s*;")
    start = m.start()
    p = _back(f.code, start - 1)
    if p >= 1 and f.code[p - 1:p + 1] == "->":
        start = _wordBefore(f.code, _back(f.code, p - 2), r"\w")[1]
    sm = stmt.match(f.code, start)
    if sm is None:
        return ("todo", f"it is in the helper {fn}(), which is not called as a plain statement")
    callerBlocks = f.enclosing(start)
    if (not callerBlocks or f.heads[callerBlocks[0][0]].kind != "function"
            or _braceless(f, start)):
        return ("todo", f"it is in the helper {fn}(), called inside a condition, loop or block")
    caller = f.heads[callerBlocks[0][0]]
    callerFn = caller.name.rsplit("::", 1)[-1]
    if (f.classOf(callerBlocks[0], caller) != cls
            or f.lineOf(start) in f.conditional
            or _threadReason(f, cls, callerFn) is not None
            or not _bodyPrefixClean(f, callerBlocks[0], start)):
        return ("todo", f"it is in the helper {fn}(), which is not called at the start of a thread")
    return ("move", cls, fnBlock, callerBlocks[0], start)


def _indent(line):
    return line[:len(line) - len(line.lstrip())]


def _definitionStart(f, fnBlock):
    """First line of a function definition, its leading comment included."""
    head = f.heads[fnBlock[0]]
    line = f.lineOf(head.namePos)
    while line > 0:
        prev = f.code[f.lineStarts[line - 1]:f.lineStarts[line]].strip()
        if not prev or prev.startswith("#") or prev[-1] in ";{}:":
            break
        line -= 1
    while line > 0:
        prevText = f.lines[line - 1]
        prevCode = f.code[f.lineStarts[line - 1]:f.lineStarts[line]].strip()
        if prevCode or not prevText.strip() or "GENERATED_CODE" in prevText:
            break
        line -= 1
    return line


def _classDeclLine(f, classBlock):
    """Line before which a member declaration goes: after the class's '{' line,
    or after the generated region that line opens."""
    line = f.lineOf(classBlock[0]) + 1
    for b, e in f.generated:
        if b < line <= e + 1 and b <= f.lineOf(classBlock[0]) <= e:
            line = e + 1
    if line > f.lineOf(classBlock[1]):
        return None
    return line


def _memberIndent(f, line, classBlock):
    last = f.lineOf(classBlock[1])
    for i in range(line, last):
        if f.code[f.lineStarts[i]:f.lineStarts[i] + len(f.lines[i])].strip():
            return _indent(f.lines[i])
    return "    "


def _plan(f, cls, moves):
    """Line edits that move the calls of class cls, or a reason they cannot."""
    reason = _derivedReason(f, cls)
    if reason:
        return None, reason
    deletes = {c.line for c, _ in moves}
    before = {}
    replace = {}
    stmts = [f.lines[c.line].rstrip("\r\n") for c, _ in moves]
    eoe = f.functionBlocks(cls, "end_of_elaboration")
    classBlocks = f.classBlocks(cls)
    if len(eoe) > 1:
        return None, "end_of_elaboration() is defined more than once in this file"
    if eoe:
        body = eoe[0]
        if f.inGenerated(f.lineOf(body[1])):
            return None, "end_of_elaboration() is in a GENERATED_CODE region"
        if f.lineOf(body[0]) in f.conditional or f.lineOf(body[1]) in f.conditional:
            return None, "end_of_elaboration() is inside an #if, #ifdef or #ifndef region"
        if re.search(r"\breturn\b", f.code[body[0]:body[1]]):
            return None, "end_of_elaboration() returns early"
        closeLine = f.lineOf(body[1])
        closeCol = body[1] - f.lineStarts[closeLine]
        if f.lineOf(body[0]) != closeLine and not f.code[f.lineStarts[closeLine]:body[1]].strip():
            inner = [i for i in range(f.lineOf(body[0]) + 1, closeLine)
                     if f.code[f.lineStarts[i]:f.lineStarts[i] + len(f.lines[i])].strip()]
            ind = (_indent(f.lines[inner[-1]]) if inner
                   else _indent(f.lines[closeLine]) + "    ")
            before[closeLine] = [ind + s.lstrip() + "\n" for s in stmts]
        else:
            line = f.lines[closeLine]
            code = " ".join(f.text[c.stmtStart:c.stmtEnd] for c, _ in moves)
            replace[closeLine] = line[:closeCol] + code + " " + line[closeCol:]
        return (deletes, before, replace), None
    for c_ in classBlocks:
        if re.search(r"\bend_of_elaboration\s*\(", f.code[c_[0]:c_[1]]):
            return None, "end_of_elaboration() is declared in the class but defined in another file"
    first = min((b for _, b in moves), key=lambda b: b[0])     # first in the file
    firstHead = f.heads[first[0]]
    start = _definitionStart(f, first)
    if f.inGenerated(start) or (start > 0 and f.inGenerated(start - 1) and "GENERATED_CODE_END" not in f.lines[start - 1]):
        return None, "there is no user region to create end_of_elaboration() in"
    if "::" not in firstHead.name:
        owner = [b for b in f.enclosing(first[0]) if f.heads[b[0]].kind == "class"][:1]
    else:
        owner = classBlocks if len(classBlocks) == 1 else []
    if owner:
        reason = _baseReason(f, owner[0], cls)
        if reason:
            return None, reason
    ind = _indent(f.lines[f.lineOf(firstHead.namePos)])
    comment = ind + "// The per-beat ports declare it before the run starts, as the channel asserts.\n"
    if "::" not in firstHead.name:
        before[start] = ([comment, ind + "void end_of_elaboration() override\n", ind + "{\n"]
                         + [s + "\n" for s in stmts] + [ind + "}\n", "\n"])
        return (deletes, before, replace), None
    if len(classBlocks) != 1:
        return None, (f"class {cls} is not defined in this file" if not classBlocks
                      else f"class {cls} is defined more than once in this file")
    declLine = _classDeclLine(f, classBlocks[0])
    if declLine is None or f.inGenerated(declLine):
        return None, f"class {cls} has no user region for the end_of_elaboration() declaration"
    before[declLine] = [_memberIndent(f, declLine, classBlocks[0]) + "void end_of_elaboration() override;\n"]
    before.setdefault(start, [])
    before[start] = ([comment, ind + f"void {cls}::end_of_elaboration()\n", ind + "{\n"]
                     + [s + "\n" for s in stmts] + [ind + "}\n", "\n"] + before[start])
    return (deletes, before, replace), None


_ALLOWED_BASE_WORDS = ("public", "protected", "private", "virtual")


def _bases(f, classBlock):
    """The base specifiers of a class block, each as its words without access
    and virtual keywords, or None when they cannot be read."""
    head = f.heads[classBlock[0]]
    rest = f.code[head.namePos + len(head.name):classBlock[0]]
    rest = re.sub(r"\bfinal\b", "", rest).strip()
    if rest.startswith(")"):
        rest = rest[1:].strip()             # SC_MODULE(cls) derives from sc_module
    if not rest:
        return []
    if rest[0] not in ":,":
        return None
    bases, depth, cur = [], 0, ""
    for c in rest[1:]:
        depth += c in "<("
        depth -= c in ">)"
        if c == "," and depth == 0:
            bases.append(cur)
            cur = ""
        else:
            cur += c
    bases.append(cur)
    return [[w for w in b.split() if w not in _ALLOWED_BASE_WORDS] for b in bases]


def _baseReason(f, classBlock, cls):
    """Why an end_of_elaboration() created in this class would hide a base
    class's, or None. Only sc_module, blockBase and the generated <cls>Base
    (<cls>Base<...> for a parameterized block) are known not to need it
    chained."""
    bases = _bases(f, classBlock)
    if bases is None:
        return f"the bases of class {cls} cannot be read"
    allowed = {"sc_module", "blockBase", f"{cls}Base"}
    for words in bases:
        name = " ".join(words).rsplit("::", 1)[-1].strip()
        # The generated base of a parameterized block is <cls>Base<config>.
        if name not in allowed and not re.fullmatch(re.escape(cls) + r"Base\s*<.*>", name):
            return (f"class {cls} derives from {' '.join(words)}, whose end_of_elaboration() "
                    f"a created override would hide; declare the calls by hand and chain to the base")
    return None


def _derivedReason(f, cls):
    """Why calls may not move into cls's end_of_elaboration() because of a
    class in this file that derives from cls, or None. Such a class may define
    its own end_of_elaboration() without calling cls's, and then the moved calls
    never run for its objects, so any derived class in the file stops the move.
    A class whose base list cannot be read, or whose base mentions cls at all
    (a template argument, std::conditional), counts as one."""
    for o, c in f.blocks:
        head = f.heads[o]
        if head.kind != "class" or head.name == cls:
            continue
        bases = _bases(f, (o, c))
        if bases is None:
            rest = f.code[head.namePos + len(head.name):o]
            if re.search(r"\b" + re.escape(cls) + r"\b", rest):
                return (f"the bases of class {head.name} in this file cannot be read and name {cls}, "
                        f"so it may derive from {cls} and hide the moved calls; declare them by hand")
            continue
        for words in bases:
            if re.search(r"\b" + re.escape(cls) + r"\b", " ".join(words)):
                return (f"class {head.name} in this file derives from {cls}; an "
                        f"end_of_elaboration() it defines without calling {cls}::end_of_elaboration() "
                        f"would skip the moved calls, so declare them by hand where both classes run them")
    return None


def _apply(f, plans):
    deletes, before, replace = set(), {}, {}
    for d, b, r in plans:
        deletes |= d
        for k, v in b.items():
            before.setdefault(k, []).extend(v)
        replace.update(r)
    out = []
    for i, line in enumerate(f.lines):
        out.extend(before.get(i, []))
        if i in deletes:
            continue
        out.append(replace.get(i, line))
    out.extend(before.get(len(f.lines), []))
    return "".join(out)


def migrateFile(text):
    """Classify every setCycleTransaction() call in one file's text. Returns
    (newText or None, applied [(line, port, function)], todos [(line, port,
    reason)]). Lines are 1-based. Advisories are left out; classifyFile()
    returns them too."""
    return classifyFile(text)[:3]


def classifyFile(text, processes=(), advisory=True):
    """migrateFile() plus the advisories: (newText or None, applied, todos,
    advisories [(line, port, reason)]). processes names the functions other
    files of the project register as processes (_processNames). With advisory
    False, or in a file with a #define that registers a process, every call
    that stays is a TODO."""
    try:
        f = _File(text)
    except _ParseError as exc:
        return None, [], [(0, "", f"the file cannot be parsed: {exc}")], []
    applied, todos, advisories = [], [], []
    todoAt = {}         # function block -> first TODO offset in it
    reach = _reachable(f, set(processes) | _processNames(f.code) | _indirectRoots(f))
    advisory = advisory and not _PROCESS_DEFINE.search(text)

    def report(line, port, reason, pos):
        """A call that stays: an advisory in a function nothing that runs
        after elaboration reaches, else a TODO."""
        fn = _unreachedFunction(f, pos, reach) if advisory else None
        if fn is not None:
            advisories.append((line, port, f"{reason}; it is in {fn}(), which no thread, method or "
                                           f"start_of_simulation() of the project reaches in this file"))
            return
        todos.append((line, port, reason))
        todoAt.setdefault(_fnBlockOf(f, pos), pos)

    byClass = {}
    for m in _CALL.finditer(f.code):
        if _inLeaveFunction(f, m.start()):
            continue
        call, reason = _readCall(f, m)
        if call is None and reason is None:
            continue
        line = f.lineOf(m.start())
        if not isinstance(call, _Call):
            report(line + 1, call or "", reason, m.start())
            continue
        site = _site(f, call)
        if site[0] == "leave":
            continue
        if site[0] == "todo":
            report(line + 1, call.port, site[1], m.start())
            continue
        byClass.setdefault(site[1], []).append((call, site[2], site[3], site[4]))
    for cls in list(byClass):
        # A call moved ahead of one that stays, in its own function or in the
        # thread that reaches it, would change their order.
        keep = []
        for c, b, thread, at in byClass[cls]:
            if (b in todoAt and todoAt[b] < c.stmtStart) or (thread in todoAt and todoAt[thread] < at):
                todos.append((c.line + 1, c.port, "an earlier setCycleTransaction() call that "
                                                  "runs before it cannot be moved"))
            else:
                keep.append((c, b, thread, at))
        if not keep:
            del byClass[cls]
            continue
        # The order the calls run in: threads in registration order, then each
        # thread's statements and helper calls in order.
        threadName = lambda t: f.heads[t[0]].name.rsplit("::", 1)[-1]
        keep.sort(key=lambda m: (_registration(f, cls, threadName(m[2])), m[3], m[0].stmtStart))
        byClass[cls] = [(c, b) for c, b, _, _ in keep]
    plans = []
    for cls, moves in byClass.items():
        plan, reason = _plan(f, cls, moves)
        if plan is None:
            todos.extend((c.line + 1, c.port, reason) for c, _ in moves)
            continue
        plans.append(plan)
        for c, fnBlock in moves:
            fn = f.heads[fnBlock[0]].name.rsplit("::", 1)[-1]
            applied.append((c.line + 1, c.port, f"{cls}::{fn}"))
    return (_apply(f, plans) if plans else None), applied, todos, advisories


# Registrations of a function the kernel runs: a thread, a method, a spawned
# process.
_PROCESS = re.compile(r"\b(?:SC_C?THREAD|SC_METHOD)\s*\(\s*([A-Za-z_]\w*)")
_SPAWN = re.compile(r"\bsc_spawn\s*\(")
_KEYWORDS = frozenset(_CONTROL + _CONTROL_BARE + _QUALIFIERS + (
    "return", "sizeof", "new", "delete", "this", "true", "false", "nullptr", "auto", "void",
    "int", "bool", "unsigned", "const_cast", "static_cast", "dynamic_cast", "reinterpret_cast"))


def _processNames(code):
    """Names of the functions code registers as processes, plus
    start_of_simulation(), which also runs after elaboration. Every name in an
    sc_spawn() call counts, since the spawned function is one of them."""
    names = {m.group(1) for m in _PROCESS.finditer(code)} | {"start_of_simulation"}
    for m in _SPAWN.finditer(code):
        depth, i = 0, m.end() - 1
        while i < len(code):
            depth += code[i] == "("
            depth -= code[i] == ")"
            if depth == 0:
                break
            i += 1
        names |= set(_IDENT.findall(code[m.end():i]))
    return names


# A #define whose body registers or spawns a process: the pass cannot see what
# the macro registers, so the file gets no advisories.
_PROCESS_DEFINE = re.compile(r"^[ \t]*#[ \t]*define\b(?:[^\n]*\\\n)*[^\n]*\b(?:SC_C?THREAD|SC_METHOD|sc_spawn)\b", re.M)
# A function named without a call: its address taken (&name, &Cls::name) or
# the name passed as an argument (std::bind(f, ...), reg(f)).
_ADDRESS = re.compile(r"&\s*(?:[A-Za-z_]\w*\s*::\s*)*([A-Za-z_]\w*)")
_ARGUMENT = re.compile(r"[(,]\s*(?:[A-Za-z_]\w*\s*::\s*)*([A-Za-z_]\w*)\s*(?=[,)])")


def _indirectRoots(f):
    """Names that may run through an indirect call, so count as reached: every
    name used in a lambda body (a lambda can be stored and called later), every
    function whose address is taken, every name passed as an argument without a
    call, and operator (a function object's call operator)."""
    names = {"operator"}
    for o, c in f.blocks:
        if f.heads[o].kind == "lambda":
            names |= set(_IDENT.findall(f.code[o:c]))
    names |= {m.group(1) for m in _ADDRESS.finditer(f.code)}
    names |= {m.group(1) for m in _ARGUMENT.finditer(f.code)}
    return names


def _reachable(f, roots):
    """Short names of the functions in this file that the named roots reach:
    the roots, then every name used in the body of a reached function. Lexical
    and by short name, so it over-approximates."""
    byName = {}
    for o, c in f.blocks:
        if f.heads[o].kind == "function":
            byName.setdefault(f.heads[o].name.rsplit("::", 1)[-1], []).append((o, c))
    reach, todo = set(roots), list(roots)
    while todo:
        for o, c in byName.get(todo.pop(), []):
            for name in _IDENT.findall(f.code[o:c]):
                if name not in reach and name not in _KEYWORDS:
                    reach.add(name)
                    todo.append(name)
    return reach


def _unreachedFunction(f, pos, reach):
    """The name of the function around pos when nothing in reach reaches it,
    else None. A call inside a lambda (which may be spawned or stored and run
    later) or outside any function is never an advisory."""
    for o, _ in f.enclosing(pos):
        h = f.heads[o]
        if h.kind in ("class", "lambda"):
            return None
        if h.kind == "function":
            fn = h.name.rsplit("::", 1)[-1]
            return None if fn in reach else fn
    return None


def _userFiles(prj, projectName):
    """C++ files under the project root, child project roots excluded."""
    rootDir = prj.projectLayout[projectName]["root"]
    others = {os.path.realpath(layout["root"]) for name, layout in prj.projectLayout.items()
              if name != projectName}
    others.discard(os.path.realpath(rootDir))
    for dirpath, dirnames, filenames in os.walk(rootDir):
        dirnames[:] = sorted(d for d in dirnames if not isSkippedDir(d)
                             and os.path.realpath(os.path.join(dirpath, d)) not in others)
        for fn in sorted(filenames):
            if fn.endswith(_CPP_EXTS):
                yield rootDir, os.path.join(dirpath, fn)


def moveCycleTransactionSites(prj, write=False):
    """Run the pass over the project's user C++. Returns a CycleDeclSiteReport."""
    projectName = prj.config.getConfig("PROJECTNAME")
    report = CycleDeclSiteReport(projectName=projectName)
    files = [(rootDir, path, _read(path)) for rootDir, path in _userFiles(prj, projectName)]
    legacy = {os.path.realpath(p) for p in legacyPortFiles(prj)}
    # A function another file registers as a process, such as a thread whose
    # class is in a .h and whose constructor is in a .cpp, is reached there.
    processes = set()
    for _, _, text in files:
        processes |= _processNames(text)
    for rootDir, path, text in files:
        if "setCycleTransaction" not in text:
            continue
        rel = os.path.relpath(path, rootDir)
        # A legacy block pair the port steps will convert (the sweep's
        # TODO_PORT files) may split a class from its thread, and it must not
        # stamp before it is ported, so its calls get no advisories.
        newText, applied, todos, advisories = classifyFile(
            text, processes, os.path.realpath(path) not in legacy)
        for line, port, where in applied:
            report.applied.append(ReportItem(
                CYCLE_DECL_MOVE, f"{rel}:{line}",
                f"{port}->setCycleTransaction() moved from {where}() into end_of_elaboration()"))
        for line, port, reason in todos:
            report.manual.append(ReportItem(
                TODO_CYCLE_DECL_SITE, f"{rel}:{line}" if line else rel,
                (f"port '{port}': " if port else "") + f"{reason}. Declare "
                f"setCycleTransaction() in the module's end_of_elaboration() by hand"))
        for line, port, reason in advisories:
            report.advisories.append(ReportItem(
                ADVISORY_CYCLE_DECL_SITE, f"{rel}:{line}",
                (f"port '{port}': " if port else "") + f"{reason}. Left in place; check that "
                f"only a constructor, before_end_of_elaboration() or end_of_elaboration() calls it"))
        if newText is not None and write:
            _write(path, newText)
    return report


def renderCycleDeclSiteReport(report, write):
    lines = [f"=== setCycleTransaction() sites: {report.projectName} ==="]
    if not report.applied and report.clean and not report.advisories:
        lines.append("  every setCycleTransaction() is declared before the run; nothing to do")
        return "\n".join(lines)
    if report.applied:
        lines.append("  moved:" if write else "  would move (run with --write):")
        for item in report.applied:
            lines.append(f"    {item.location}  {item.kind}  {item.message}")
    if report.manual:
        lines.append("  manual TODO:")
        for item in report.manual:
            lines.append(f"    {item.location}  {item.kind}  {item.message}")
    if report.advisories:
        lines.append("  advisory:")
        for item in report.advisories:
            lines.append(f"    {item.location}  {item.kind}  {item.message}")
    return "\n".join(lines)
