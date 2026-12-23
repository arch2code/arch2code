"""Rename references to an interface's old SystemVerilog name, `<type>_if`, to the
name its definition now gives it (`svInterfaceName`; every a2c-shipped type is
`a2c_<type>_if`, so a2c's interfaces cannot clash with a third-party module or
interface of the old name, such as caliptra-ss i3c-core's module `ahb_if`).

`make gen` fixes the generated regions. This pass reaches the rest:

- In a file that carries GENERATED_CODE markers (an a2c block file), every
  reference in a user region is renamed with --write, else listed.
- In any other SV file under the project root, every reference is listed for
  a manual rename, nothing is rewritten: such a file may be third-party RTL in
  which the old name is that party's own module. `<old>.<modport>`,
  `virtual <old>` and `interface <old>` can only name an interface; an
  instance, `<old> #(...) u (...)` or `<old> u (...)`, may also be a module.

DB-backed: the new names come from interface_defs.
"""

import os
import re
from dataclasses import dataclass, field

from pysrc.migrateCommon import _read, _write, isSkippedDir, userRegionLines
import pysrc.intf_gen_utils as intf_gen_utils


INTF_SV_RENAME = "INTF_SV_RENAME"
TODO_INTF_SV_NAME = "TODO_INTF_SV_NAME"

_SV_EXTS = (".sv", ".svh", ".v", ".vh")


@dataclass(frozen=True)
class ReportItem:
    kind: str
    location: str
    message: str


@dataclass
class IntfSvNameReport:
    projectName: str
    applied: list = field(default_factory=list)   # list[ReportItem]
    manual: list = field(default_factory=list)    # list[ReportItem]

    @property
    def clean(self):
        return not self.manual


def renamedIntfSvNames(interface_defs):
    """Map each old SV interface name `<type>_if` to its current name, for the
    types whose definition sets another name."""
    out = dict()
    for row in interface_defs.values():
        if not isinstance(row, dict):
            continue
        t = row['interface_type']
        new = intf_gen_utils.sv_intf_name(t, interface_defs)
        if new != f"{t}_if":
            out[f"{t}_if"] = new
    return out


def _namesRe(names):
    return "|".join(re.escape(n) for n in sorted(names, key=len, reverse=True))


def renameIntfSvNames(prj, write=False):
    """Rename (write) or list every user-region reference to an old interface
    name in the project tree's SV files. Returns an IntfSvNameReport."""
    projectName = prj.config.getConfig("PROJECTNAME")
    report = IntfSvNameReport(projectName=projectName)
    renamed = renamedIntfSvNames(prj.data.get('interface_defs', {}))
    if not renamed:
        return report
    anyRe = re.compile(r"\b(" + _namesRe(renamed) + r")\b")
    onlyIntfRe = re.compile(r"(?:\b(?:virtual|interface)\s+(?:interface\s+)?\b(" + _namesRe(renamed)
                            + r")\b|\b(" + _namesRe(renamed) + r")\s*\.\s*[A-Za-z_]\w*)")
    instanceRe = re.compile(r"\b(" + _namesRe(renamed) + r")\s*(?:#\s*\(|[A-Za-z_]\w*\s*(?:\[[^\]]*\]\s*)*\()")
    rootDir = prj.projectLayout[projectName]["root"]
    for dirpath, dirnames, filenames in os.walk(rootDir):
        dirnames[:] = sorted(d for d in dirnames if not isSkippedDir(d))
        for fn in sorted(filenames):
            if not fn.endswith(_SV_EXTS):
                continue
            path = os.path.join(dirpath, fn)
            rel = os.path.relpath(path, rootDir)
            text = _read(path)
            if not anyRe.search(text):
                continue
            if "GENERATED_CODE_BEGIN" not in text:
                for i, line in enumerate(text.splitlines()):
                    for m in onlyIntfRe.finditer(line):
                        old = m.group(1) or m.group(2)
                        report.manual.append(ReportItem(
                            TODO_INTF_SV_NAME, f"{rel}:{i + 1}",
                            f"'{old}' is the old name of the SV interface '{renamed[old]}'. "
                            f"Rename it if it names the a2c interface"))
                    if onlyIntfRe.search(line):
                        continue
                    for m in instanceRe.finditer(line):
                        old = m.group(1)
                        report.manual.append(ReportItem(
                            TODO_INTF_SV_NAME, f"{rel}:{i + 1}",
                            f"'{old}' instance: the old name of the SV interface '{renamed[old]}', "
                            f"or a module of that name. Rename it if it names the a2c interface"))
                continue
            lines = text.splitlines(keepends=True)
            changed = False
            for i, _ in userRegionLines(text):
                new = anyRe.sub(lambda m: renamed[m.group(1)], lines[i])
                if new != lines[i]:
                    for old in sorted(set(anyRe.findall(lines[i]))):
                        report.applied.append(ReportItem(
                            INTF_SV_RENAME, f"{rel}:{i + 1}", f"'{old}' -> '{renamed[old]}'"))
                    lines[i] = new
                    changed = True
            if changed and write:
                _write(path, "".join(lines))
    return report


def renderIntfSvNameReport(report, write):
    lines = [f"=== SV interface names in user code: {report.projectName} ==="]
    if not report.applied and report.clean:
        lines.append("  no user SV names an interface by its old name; nothing to do")
        return "\n".join(lines)
    if report.applied:
        lines.append("  renamed:" if write else "  would rename (run with --write):")
        for item in report.applied:
            lines.append(f"    {item.location}  {item.message}")
    if report.manual:
        lines.append("  manual TODO:")
        for item in report.manual:
            lines.append(f"    {item.location}  {item.kind}  {item.message}")
    return "\n".join(lines)
