"""Move each setCycleTransaction() call a thread makes at its start into the
module's end_of_elaboration() (migrate level 1).

A channel's setCycleTransaction() can create or drop its multicycle buffer, so it
asserts once the run has started (common/systemc/portBase.h). A model that
declares a port per beat from an SC_THREAD body now fails at time 0. This pass
finds every call in the project's user C++ (.cppm, .cpp, .h under the project
root, child project trees excluded) and sorts it by the function it sits in:

- a constructor, before_end_of_elaboration() or end_of_elaboration(), or a
  setCycleTransaction() override that forwards the call: left alone;
- the start of an SC_THREAD or SC_CTHREAD body, or of a member function whose
  one call is at the start of such a body: moved with --write into the class's
  end_of_elaboration(), which is created when the file has none;
- anywhere else: reported as TODO_CYCLE_DECL_SITE.

"At the start" means only other such moves come before it in the body. A
movable call is a statement on its own line, `<member>->setCycleTransaction(<arg>);`,
whose member is a plain identifier and whose argument is empty or a PORTTYPE_
literal.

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


CYCLE_DECL_MOVE = "CYCLE_DECL_MOVE"
TODO_CYCLE_DECL_SITE = "TODO_CYCLE_DECL_SITE"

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
        q = _back(code, start - 1)
        if q >= 0 and code[q] == "," or (q >= 0 and code[q] == ":" and (q == 0 or code[q - 1] != ":")):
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
    found = list(re.finditer(r"\b(?:class|struct|union)\s+([A-Za-z_]\w*)", head))
    if found:
        return _Head("class", found[-1].group(1), i + 1 + found[-1].start(1))
    return _Head("other")


class _File:
    """One parsed C++ file: its text, code-only text, brace blocks and heads."""

    def __init__(self, text):
        self.text = text
        self.code = _codeOnly(text)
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

    def isThread(self, fn):
        return re.search(r"\bSC_C?THREAD\s*\(\s*" + re.escape(fn) + r"\s*[,)]", self.code) is not None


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
    return not _MOVABLE_STMT.sub("", prefix).strip()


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


def _site(f, call):
    """Where call sits: ('leave',), ('move', cls, functionBlock) or
    ('todo', reason)."""
    blocks = f.enclosing(call.stmtStart)
    fnBlock = None
    for b in blocks:
        h = f.heads[b[0]]
        if h.kind in ("lambda", "class"):
            break
        if h.kind == "function":
            fnBlock = b
            break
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
    if blocks[0] != fnBlock:
        kind = f.heads[blocks[0][0]].kind
        return ("todo", "it is inside a condition or loop" if kind == "control"
                else "it is inside a nested block")
    if cls is None:
        return ("todo", f"{fn}() is not a member function of a class in this file")
    if not _bodyPrefixClean(f, fnBlock, call.stmtStart):
        return ("todo", f"it is not at the start of {fn}(): other code runs before it")
    if f.isThread(fn):
        return ("move", cls, fnBlock)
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
        return ("todo", f"it is in the helper {fn}(), which is called "
                        f"{'more than once' if calls else 'nowhere in this file'}")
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
    if not callerBlocks or f.heads[callerBlocks[0][0]].kind != "function":
        return ("todo", f"it is in the helper {fn}(), called inside a condition, loop or block")
    caller = f.heads[callerBlocks[0][0]]
    callerFn = caller.name.rsplit("::", 1)[-1]
    if (f.classOf(callerBlocks[0], caller) != cls or not f.isThread(callerFn)
            or not _bodyPrefixClean(f, callerBlocks[0], start)):
        return ("todo", f"it is in the helper {fn}(), which is not called at the start of a thread")
    return ("move", cls, fnBlock)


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
    first = moves[0][1]
    firstHead = f.heads[first[0]]
    start = _definitionStart(f, first)
    if f.inGenerated(start) or (start > 0 and f.inGenerated(start - 1) and "GENERATED_CODE_END" not in f.lines[start - 1]):
        return None, "there is no user region to create end_of_elaboration() in"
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
    reason)]). Lines are 1-based."""
    try:
        f = _File(text)
    except _ParseError as exc:
        return None, [], [(0, "", f"the file cannot be parsed: {exc}")]
    applied, todos = [], []
    byClass = {}
    for m in _CALL.finditer(f.code):
        if _inLeaveFunction(f, m.start()):
            continue
        call, reason = _readCall(f, m)
        if call is None and reason is None:
            continue
        line = f.lineOf(m.start())
        if not isinstance(call, _Call):
            todos.append((line + 1, call or "", reason))
            continue
        site = _site(f, call)
        if site[0] == "leave":
            continue
        if site[0] == "todo":
            todos.append((line + 1, call.port, site[1]))
            continue
        byClass.setdefault(site[1], []).append((call, site[2]))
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
    return (_apply(f, plans) if plans else None), applied, todos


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
    for rootDir, path in _userFiles(prj, projectName):
        text = _read(path)
        if "setCycleTransaction" not in text:
            continue
        rel = os.path.relpath(path, rootDir)
        newText, applied, todos = migrateFile(text)
        for line, port, where in applied:
            report.applied.append(ReportItem(
                CYCLE_DECL_MOVE, f"{rel}:{line}",
                f"{port}->setCycleTransaction() moved from {where}() into end_of_elaboration()"))
        for line, port, reason in todos:
            report.manual.append(ReportItem(
                TODO_CYCLE_DECL_SITE, f"{rel}:{line}" if line else rel,
                (f"port '{port}': " if port else "") + f"{reason}. Declare "
                f"setCycleTransaction() in the module's end_of_elaboration() by hand"))
        if newText is not None and write:
            _write(path, newText)
    return report


def renderCycleDeclSiteReport(report, write):
    lines = [f"=== setCycleTransaction() sites: {report.projectName} ==="]
    if not report.applied and report.clean:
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
    return "\n".join(lines)
