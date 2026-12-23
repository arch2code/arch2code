"""Register specification site: an Antora site source written from the
project database by getRegSpecView. Every name, address, layout and line of
description comes from the view; the styling comes from the regspecUi
template folder."""

import html
import json
import os
import re
import shutil

import pysrc.arch2codeGlobals as a2cGlobals
from pysrc.arch2codeHelper import printError, warningAndErrorReport
from pysrc.regAccessTypes import ACCESS_TYPES

A2C_BASE = os.path.dirname(os.path.dirname(os.path.realpath(__file__)))
UI_BUNDLE = os.path.join(A2C_BASE, 'antora', 'ui-bundle.zip')
# The templates: map holds files the renderer opens, so the styling folder is
# found from the builder location instead.
UI_DIR = os.path.join(A2C_BASE, 'templates', 'doc', 'regspec', 'supplemental-ui')
# Written into every folder --regspec fills; a folder that has other files and
# no marker is refused.
MARKER = '.a2c-regspec'

BUS_BITS = 32
REGISTERS_LABEL = 'Registers'
MEMORIES_LABEL = 'Memories and MEM registers'
MONO_CHAR_PX = 6.7
SANS_CHAR_PX = 6.6
BLOCK_COLORS = 8
LABEL_GAP = 8
DETAILS_ABOVE = 4


# YAML text reaches three kinds of output. None of them may carry a line break
# of its own: a line of "++++" would end the passthrough block around it.
def esc(text):
    """HTML element content; a line break becomes <br>."""
    return '<br>'.join(html.escape(line) for line in str(text).splitlines())


def attr(text):
    """An HTML attribute value or SVG text; a line break becomes a character
    reference."""
    return '&#10;'.join(html.escape(line) for line in str(text).splitlines())


def adoc(text, element=None):
    """AsciiDoc inline text (titles and headings), passed through as HTML so
    that no AsciiDoc markup or attribute reference in it applies; wrapped in
    the HTML element given."""
    escaped = ' '.join(html.escape(line) for line in str(text).splitlines())
    if element:
        escaped = f"<{element}>{escaped}</{element}>"
    return 'pass:[' + escaped.replace('\\', '&#92;').replace(']', '\\]') + ']'


def token(name):
    """A page name or anchor made of the characters every URL keeps."""
    return re.sub(r'[^A-Za-z0-9_]', '_', name)


def hexAddr(value, digits=8):
    """0x0000_4000: hex in groups of four digits."""
    text = f"{value:0{digits}X}"
    groups = [text[max(i - 4, 0):i] for i in range(len(text), 0, -4)]
    return '0x' + '_'.join(reversed(groups))


def hexOffset(value, digits):
    return f"0x{value:0{digits}X}"


def hexValue(value, width):
    return hexAddr(value, (width + 3) // 4)


def wordOffset(word):
    return f"+0x{word * BUS_BITS // 8:X}"


def resetValue(value, width):
    """Hex reset for a table cell, with a line-break chance after each digit-group underscore."""
    return hexValue(value, width).replace('_', '_<wbr>')


def breakableName(name):
    """An identifier for a narrow cell, with a line-break chance after each
    underscore and before each capital that ends a lower-case run."""
    return re.sub(r'(?<=_)|(?<=[a-z0-9])(?=[A-Z])', '<wbr>', esc(name))


def arraySuffix(reg):
    return f"[{reg['count']}]" if reg['count'] is not None else ''


def badge(access):
    label = 'MEM' if access == 'memory' else access.upper()
    return f'<span class="rs-acc rs-acc-{access}">{label}</span>'


def legendText(access):
    accessType = ACCESS_TYPES[access]
    if accessType.regType != 'ext' or access == 'ext':
        return accessType.behavior
    if accessType.changesOnRead:
        return (f"{accessType.behavior}. Reads do not reach the owning block yet, so the clear or set on read "
                f"does not happen; the block implements the rest as {accessType.regType}")
    return (f"{accessType.behavior}. The owning block implements it as {accessType.regType} until the "
            f"generators support it natively")


def memBadge(mode):
    return f'<span class="rs-acc rs-acc-memory">MEM</span> <span class="rs-mode">{mode.upper()}</span>'


def fieldBits(field):
    return f"[{field['msb']}]" if field['width'] == 1 else f"[{field['msb']}:{field['lsb']}]"


def firmwareBase(window):
    return ' + '.join(window['baseDefines'])


def firmwareAddress(window, obj):
    return f"{firmwareBase(window)} + {obj['define']}"


def passBlock(htmlText):
    return f"++++\n{htmlText}\n++++\n"


def table(cls, headers, rows):
    head = ''.join(f'<th class="{c}">{esc(h)}</th>' for h, c in headers)
    body = ''.join('<tr>' + ''.join(f'<td class="{c}">{cell}</td>' for cell, (_, c) in zip(row, headers)) + '</tr>'
                   for row in rows)
    return (f'<div class="rs-tablewrap"><table class="rs-table {cls}"><thead><tr>{head}</tr></thead>'
            f'<tbody>{body}</tbody></table></div>')


def metaChip(key, value):
    return f'<span class="rs-mchip"><span class="rs-mchip-k">{esc(key)}</span> {value}</span>'


def distinct(values):
    return ' / '.join(dict.fromkeys(values))


def registerWords(layout):
    """The bus words the fields of a layout occupy; the decoded range can be
    longer (sized for the widest variant)."""
    return (layout['width'] + BUS_BITS - 1) // BUS_BITS


def counts(block):
    registers = sum(1 for r in block['registers'] if r['regType'] != 'memory')
    return registers, len(block['registers']) - registers + len(block['memories'])


def instanceLabel(window):
    return window['path'][-1]


def instancesLabel(layout):
    return ', '.join(
        f'<code title="{attr(".".join(i["path"]))}">{esc(i["instance"])}</code>'
        + (' (' + ', '.join(f'<code>{esc(k)}</code> = {esc(v)}' for k, v in i['values'].items()) + ')'
           if i['values'] else '')
        for i in layout['instances'])


def bitfieldSvg(reg, layout, svgId):
    """One layout of a register as rows of 32 equal bit cells, the most
    significant word on top, each field a box over its bits. A name that does
    not fit inside its field (an array element may put its index on a second
    line) is written below the row, joined to the field by a leader. Bits
    above the layout's width and Reserved fields are hatched."""
    words = registerWords(layout)
    cellW, boxH, numH, rowGap, lineH = 24, 40, 15, 14, 16
    labelW = int(len(f"{wordOffset(words - 1)} [{words * BUS_BITS - 1}:{(words - 1) * BUS_BITS}]") * 6.2 + 14) \
        if words > 1 else 0
    gridW = labelW + BUS_BITS * cellW + 2
    body, minX, width, y = [], 0, gridW, 0
    for row in range(words):
        word = words - 1 - row
        hiBit, loBit = word * BUS_BITS + BUS_BITS - 1, word * BUS_BITS
        top = y + numH
        if labelW:
            body.append(f'<text class="rs-bits-row" x="{labelW - 8}" y="{top + boxH / 2 + 4}" '
                        f'text-anchor="end">{wordOffset(word)} [{hiBit}:{loBit}]</text>')
        for bit in range(hiBit, loBit - 1, -1):
            cx = labelW + 1 + (hiBit - bit) * cellW + cellW / 2
            body.append(f'<text class="rs-bitno" x="{cx}" y="{top - 4}" text-anchor="middle">{bit}</text>')
        segments = []
        if layout['width'] - 1 < hiBit:
            segments.append((None, hiBit, max(layout['width'], loBit), None))
        for index, field in enumerate(layout['fields']):
            msb, lsb = min(field['msb'], hiBit), max(field['lsb'], loBit)
            if msb >= lsb:
                segments.append((field, msb, lsb, index))
        outside = []
        for field, msb, lsb, index in segments:
            x = labelW + 1 + (hiBit - msb) * cellW
            w = (msb - lsb + 1) * cellW
            span = f"[{msb}]" if msb == lsb else f"[{msb}:{lsb}]"
            if field is None:
                title = f"Bits {span}: reserved"
                cls, fill = 'rs-res', f' fill="url(#{svgId}-hatch)"'
            else:
                partial = '' if (msb, lsb) == (field['msb'], field['lsb']) else f" (bits {span})"
                title = (f"{field['name']} {fieldBits(field)}{partial}, reset {hexValue(field['reset'], field['width'])}"
                         + (f": {field['desc']}" if field['desc'] else ''))
                cls, fill = (('rs-fld rs-res', f' fill="url(#{svgId}-hatch)"') if field['reserved']
                             else (f"rs-fld rs-fld-{index % 2}", ''))
            body.append(f'<g class="rs-seg"><title>{attr(title)}</title>'
                        f'<rect class="{cls}" x="{x}" y="{top}" width="{w}" height="{boxH}"{fill}/>')
            for bit in range(1, msb - lsb + 1):
                tx = x + bit * cellW
                body.append(f'<line class="rs-tick" x1="{tx}" y1="{top + boxH - 5}" x2="{tx}" y2="{top + boxH}"/>')
            cx = x + w / 2
            if field is None:
                if len('reserved') * SANS_CHAR_PX + 8 <= w:
                    body.append(f'<text class="rs-res-name" x="{cx}" y="{top + boxH / 2 + 4}" '
                                f'text-anchor="middle">reserved</text>')
            elif len(field['name']) * MONO_CHAR_PX + 8 <= w:
                size = f"{field['width']}b" if field['width'] > 1 and (msb, lsb) == (field['msb'], field['lsb']) else ''
                if size and len(size) * MONO_CHAR_PX * 0.85 + 8 <= w:
                    body.append(f'<text class="rs-fld-name" x="{cx}" y="{top + 17}" text-anchor="middle">'
                                f'{attr(field["name"])}</text><text class="rs-fld-size" x="{cx}" y="{top + 32}" '
                                f'text-anchor="middle">{size}</text>')
                else:
                    body.append(f'<text class="rs-fld-name" x="{cx}" y="{top + boxH / 2 + 4}" '
                                f'text-anchor="middle">{attr(field["name"])}</text>')
            elif field['index'] is not None and \
                    max(len(field['base']), len(f"[{field['index']}]")) * MONO_CHAR_PX + 8 <= w:
                body.append(f'<text class="rs-fld-name" x="{cx}" y="{top + 17}" text-anchor="middle">'
                            f'{attr(field["base"])}</text><text class="rs-fld-name" x="{cx}" y="{top + 31}" '
                            f'text-anchor="middle">[{field["index"]}]</text>')
            else:
                outside.append((cx, field['name']))
            body.append('</g>')
        # Outside labels run away from the middle of the row's outside labels,
        # the left half leftwards and the right half rightwards, each half placed
        # from its outer end inwards; so a label can only cover leaders of labels
        # already placed. It takes the first line where it overlaps no label, no
        # leader running on below that line passes through it, and its own
        # leader passes no label on a line above.
        outside.sort()
        half = len(outside) // 2
        placed = []
        for (cx, name), side in ([(o, -1) for o in outside[:half]] + [(o, 1) for o in reversed(outside[half:])]):
            textW = len(name) * MONO_CHAR_PX
            lo, hi = (cx - 8 - textW, cx) if side < 0 else (cx, cx + 8 + textW)
            line = 0
            while any((pl == line and plo < hi + LABEL_GAP and lo < phi + LABEL_GAP)
                      or (pl > line and lo - 3 <= pcx <= hi + 3)
                      or (pl < line and plo - 3 <= cx <= phi + 3)
                      for pcx, pl, plo, phi in placed):
                line += 1
            placed.append((cx, line, lo, hi))
            ly = top + boxH + 6 + line * lineH + lineH / 2
            anchor = '' if side > 0 else ' text-anchor="end"'
            body.append(f'<path class="rs-leader" d="M{cx} {top + boxH} V{ly} H{cx + 5 * side}"/>'
                        f'<text class="rs-fld-out" x="{cx + 8 * side}" y="{ly + 4}"{anchor}>{attr(name)}</text>')
            minX, width = min(minX, lo - 4), max(width, hi + 4)
        lines = 1 + max((p[1] for p in placed), default=-1)
        y = top + boxH + (6 + lines * lineH if lines else 0) + rowGap
    height = y - rowGap + 2
    minX, width = int(minX - 0.5), int(width + 0.5)
    head = (f'<svg class="rs-bits" id="{svgId}" xmlns="http://www.w3.org/2000/svg" viewBox="{minX} 0 {width - minX} {height}" '
            f'width="{width - minX}" height="{height}" role="img" aria-label="{attr(reg["name"])} bit fields">'
            f'<defs><pattern id="{svgId}-hatch" width="6" height="6" patternUnits="userSpaceOnUse" '
            f'patternTransform="rotate(45)"><rect width="6" height="6" class="rs-res-bg"/>'
            f'<line x1="0" y1="0" x2="0" y2="6" class="rs-res-line"/></pattern></defs>')
    return f'<div class="rs-bits-wrap">{head}{"".join(body)}</svg></div>'


def addressStrip(windows, colorOf, pageOf, blocks):
    """Every window as a segment of one bar, proportional to its size and
    colored by its block type, with the unmapped gaps hatched; a legend of the
    block types follows."""
    ordered = sorted(windows, key=lambda w: w['base'])
    end = max(w['base'] + w['size'] for w in ordered)
    decoded = sum(w['size'] for w in ordered)
    width, barY, barH, bandH = 1000, 24, 56, 14
    scale = width / end
    out = [f'<svg class="rs-strip" xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {barY + barH + 22}" '
           f'role="img" aria-label="Address map">',
           '<defs><pattern id="rs-strip-hatch" width="6" height="6" patternUnits="userSpaceOnUse" '
           'patternTransform="rotate(45)"><rect width="6" height="6" class="rs-res-bg"/>'
           '<line x1="0" y1="0" x2="0" y2="6" class="rs-res-line"/></pattern></defs>',
           f'<rect class="rs-strip-gap" x="0" y="{barY}" width="{width}" height="{barH}" fill="url(#rs-strip-hatch)">'
           f'<title>unmapped</title></rect>']
    for w in ordered:
        x, sw = w['base'] * scale, w['size'] * scale
        label = w['instance']
        title = (f"{'.'.join(w['path'])} ({w['block']}): {hexAddr(w['base'])} to "
                 f"{hexAddr(w['base'] + w['size'] - 1)}")
        out.append(f'<a href="{pageOf[w["blockKey"]]}.html"><g class="rs-strip-seg {colorOf[w["blockKey"]]}">'
                   f'<title>{attr(title)}</title>'
                   f'<rect class="rs-strip-body" x="{x:.2f}" y="{barY}" width="{sw:.2f}" height="{barH}"/>'
                   f'<rect class="rs-strip-band" x="{x:.2f}" y="{barY}" width="{sw:.2f}" height="{bandH}"/>')
        if len(label) * MONO_CHAR_PX * 1.15 + 8 <= sw:
            out.append(f'<text x="{x + sw / 2:.2f}" y="{barY + bandH + (barH - bandH) / 2 + 4}" '
                       f'text-anchor="middle">{attr(label)}</text>')
        out.append('</g></a>')
    out.append(f'<text class="rs-strip-addr" x="0" y="{barY - 6}">{hexAddr(0)}</text>'
               f'<text class="rs-strip-addr" x="{width}" y="{barY - 6}" text-anchor="end">{hexAddr(end - 1)}</text>'
               f'<text class="rs-strip-addr" x="0" y="{barY + barH + 17}">{len(ordered)} windows, '
               f'{hexAddr(decoded)} bytes decoded</text>')
    out.append('</svg>')
    legend = ''.join(f'<a class="rs-key {colorOf[b["blockKey"]]}" href="{pageOf[b["blockKey"]]}.html">'
                     f'<span class="rs-swatch"></span><code>{esc(b["block"])}</code></a>' for b in blocks)
    return f'<div class="rs-strip-wrap">{"".join(out)}</div><div class="rs-strip-key">{legend}</div>'


class RegSpecSite:
    def __init__(self, view):
        self.view = view
        self.windows = view['windows']
        top = max(w['base'] + w['size'] - 1 for w in self.windows)
        self.addrDigits = max(8, len(f"{top:X}"))
        self.colorOf = {b['blockKey']: f"rs-cat-{i + 1}" if i < BLOCK_COLORS else 'rs-cat-o'
                        for i, b in enumerate(view['blocks'])}
        # Block pages live in blocks/, apart from the index pages. A name that
        # two blocks share (from different contexts) is numbered.
        self.pageOf, self.shared = dict(), set()
        taken = dict()
        for b in view['blocks']:
            name = token(b['block'])
            taken[name] = taken.get(name, 0) + 1
            self.pageOf[b['blockKey']] = f"blocks/{name}" + (f"_{taken[name]}" if taken[name] > 1 else '')
        self.shared |= {b['block'] for b in view['blocks'] if taken[token(b['block'])] > 1}
        self.anchors = {b['blockKey']: self.blockAnchors(b) for b in view['blocks']}

    @staticmethod
    def blockAnchors(block):
        anchors, used = dict(), set()
        for kind, rows, nameKey in (('reg', block['registers'], 'name'), ('mem', block['memories'], 'name')):
            for row in rows:
                anchor = f"{kind}-{token(row[nameKey])}"
                while anchor in used:
                    anchor += '_'
                used.add(anchor)
                anchors[(kind, row[nameKey])] = anchor
        return anchors

    def addr(self, value):
        return hexAddr(value, self.addrDigits)

    def offsetDigits(self, block):
        size = max(w['size'] for w in block['windows'])
        return 2 * ((len(f"{size - 1:X}") + 1) // 2)

    # ---- pages ----
    def pages(self):
        pages = {'index.adoc': self.overviewPage(), 'register-index.adoc': self.indexPage()}
        for block in self.view['blocks']:
            pages[f"{self.pageOf[block['blockKey']]}.adoc"] = self.blockPage(block)
        return pages

    def nav(self):
        # Each block entry takes its text from the page title.
        lines = ['* xref:index.adoc[Overview]', '* xref:register-index.adoc[Register index]', '* Blocks']
        lines += [f"** xref:{self.pageOf[b['blockKey']]}.adoc[]" for b in self.view['blocks']]
        return '\n'.join(lines) + '\n'

    def blockLink(self, block):
        return f'<a href="{self.pageOf[block["blockKey"]]}.html"><code>{esc(block["block"])}</code></a>'

    def overviewPage(self):
        v = self.view
        blocks = v['blocks']
        nRegs = sum(counts(b)[0] for b in blocks)
        nMems = sum(counts(b)[1] for b in blocks)
        nFields = sum(len(r['layouts'][0]['fields']) for b in blocks for r in b['registers'] if r['regType'] != 'memory')
        stats = [('Block types', len(blocks)), ('Instances', len(self.windows)), (REGISTERS_LABEL, nRegs),
                 ('Fields', nFields), (MEMORIES_LABEL, nMems)]
        tiles = ''.join(f'<div class="rs-stat"><span class="rs-stat-n">{n}</span>'
                        f'<span class="rs-stat-k">{esc(k)}</span></div>' for k, n in stats)
        lead = (f'<p class="rs-lead">{esc(v["top"]["desc"])}</p>'
                f'<p class="rs-sub">Design <code>{esc(v["project"])}</code>, top instance '
                f'<code>{esc(v["top"]["instance"])}</code> (block <code>{esc(v["top"]["block"])}</code>).</p>')
        byKey = {b['blockKey']: b for b in blocks}
        rows = [[f'<code>{".<wbr>".join(esc(p) for p in w["path"])}</code>',
                 f'<span class="rs-blk {self.colorOf[w["blockKey"]]}"><span class="rs-swatch"></span>'
                 f'{self.blockLink(byKey[w["blockKey"]])}</span>',
                 f'<code>{self.addr(w["base"])}</code>', f'<code>{self.addr(w["base"] + w["size"] - 1)}</code>',
                 f'<code>{hexAddr(w["size"], 1)}</code>']
                for w in sorted(self.windows, key=lambda w: w['base'])]
        amap = table('rs-amap', [('Instance', 'rs-path'), ('Block', 'rs-name'), ('Base', 'rs-addr'),
                                 ('End', 'rs-addr'), ('Size', 'rs-addr')], rows)
        blockRows = [[self.blockLink(b), str(len(b['windows'])), str(counts(b)[0]), str(counts(b)[1]), esc(b['desc'])]
                     for b in blocks]
        btable = table('rs-blocks', [('Block', 'rs-name'), ('Instances', 'rs-num'), (REGISTERS_LABEL, 'rs-num'),
                                     (MEMORIES_LABEL, 'rs-num'), ('Description', 'rs-desc')], blockRows)
        used = {r['accessType'] for b in blocks for r in b['registers']}
        if any(b['memories'] for b in blocks):
            used.add('memory')
        legend = ''.join(f'<dt>{badge(access)}</dt><dd>{esc(legendText(access))}</dd>'
                         for access in ACCESS_TYPES if access in used)
        return (f"= {adoc(v['project'] + ' register specification')}\n:page-role: rs-page\n\n"
                + passBlock(f'<div class="rs-head is-before-toc">{lead}<div class="rs-stats">{tiles}</div>'
                            f'<dl class="rs-legend">{legend}</dl></div>')
                + "\n[#address-map]\n== Address map\n\n"
                + passBlock(addressStrip(self.windows, self.colorOf, self.pageOf, blocks) + amap)
                + "\n[#block-types]\n== Block types\n\n" + passBlock(btable))

    def indexPage(self):
        rows = []
        for block in self.view['blocks']:
            page, anchors = self.pageOf[block['blockKey']], self.anchors[block['blockKey']]
            for w in block['windows']:
                for kind, objs in (('reg', block['registers']), ('mem', block['memories'])):
                    for o in objs:
                        rows.append((w['base'] + o['offset'], [
                            f'<code>{self.addr(w["base"] + o["offset"])}</code>',
                            f'<a href="{page}.html#{anchors[(kind, o["name"])]}"><code>'
                            f'{esc(o["name"] + (arraySuffix(o) if kind == "reg" else ""))}</code></a>',
                            badge(o['accessType']) if kind == 'reg' else memBadge(o['access']),
                            f'<code title="{attr(".".join(w["path"]))}">{esc(instanceLabel(w))}</code>',
                            self.blockLink(block), esc(o['desc'])]))
        rows.sort(key=lambda r: r[0])
        t = table('rs-index', [('Address', 'rs-addr'), ('Register', 'rs-name'), ('Access', 'rs-acc-col'),
                               ('Instance', 'rs-name'), ('Block', 'rs-name'), ('Description', 'rs-desc')],
                  [r[1] for r in rows])
        intro = f'<p class="rs-sub">{len(rows)} registers and memories of every instance, in address order.</p>'
        search = ('<div class="rs-filter"><input type="search" id="rs-filter" autocomplete="off" '
                  'placeholder="Filter by name, instance, block, address or description" '
                  'aria-label="Filter the register index">'
                  f'<span class="rs-filter-count" id="rs-filter-count" aria-live="polite">{len(rows)} of {len(rows)}</span></div>')
        return "= Register index\n:page-role: rs-page\n\n" + passBlock(intro + search + t)

    def blockPage(self, block):
        digits = self.offsetDigits(block)
        anchors = self.anchors[block['blockKey']]
        regs = sorted(block['registers'], key=lambda r: r['offset'])
        mems = sorted(block['memories'], key=lambda m: m['offset'])
        nRegs, nMems = counts(block)
        sizes = sorted({w['size'] for w in block['windows']})
        chips = [f"{len(block['windows'])} instance{'s' if len(block['windows']) != 1 else ''}",
                 f"{nRegs} {REGISTERS_LABEL.lower()}", f"{nMems} {MEMORIES_LABEL[0].lower()}{MEMORIES_LABEL[1:]}",
                 f"{hexAddr(sizes[0], 1)} byte window" if len(sizes) == 1 else
                 f"{hexAddr(sizes[0], 1)} to {hexAddr(sizes[-1], 1)} byte windows"]
        if block['block'] in self.shared:
            chips.append(f"defined in {block['context']}")
        head = (f'<div class="rs-head is-before-toc"><p class="rs-lead">{esc(block["desc"])}</p><p class="rs-chips">'
                + ''.join(f'<span class="rs-chip">{esc(c)}</span>' for c in chips) + '</p></div>')
        inst = ''.join(
            f'<div class="rs-inst-cell" title="{attr(".".join(w["path"]))}: {self.addr(w["base"])} to '
            f'{self.addr(w["base"] + w["size"] - 1)}"><span class="rs-inst-row"><code class="rs-inst-name">'
            f'{esc(instanceLabel(w))}</code><code>{self.addr(w["base"])}</code></span>'
            f'<code class="rs-inst-fw">{esc(firmwareBase(w))}</code></div>' for w in block['windows'])
        parts = [f"= {adoc(block['block'], 'code')}\n:page-role: rs-page rs-block\n\n", passBlock(head)]
        if regs:
            summary = table('rs-summary', [('Offset', 'rs-addr'), ('Register', 'rs-name'), ('Access', 'rs-acc-col'),
                                           ('Width', 'rs-num'), ('Reset', 'rs-reset'), ('Description', 'rs-desc')],
                            [[f'<code>{hexAddr(r["offset"], digits)}</code>',
                              f'<a href="#{anchors[("reg", r["name"])]}"><code>{esc(r["name"])}'
                              f'{arraySuffix(r)}</code></a>',
                              badge(r['accessType']), distinct(str(l['width']) for l in r['layouts']),
                              '<code>' + distinct(resetValue(l['reset'], l['width']) for l in r['layouts']) + '</code>',
                              esc(r['desc'])] for r in regs])
            parts += ["\n[#register-summary]\n== Register summary\n\n", passBlock(summary)]
        if mems:
            msum = table('rs-summary', [('Offset', 'rs-addr'), ('Memory', 'rs-name'), ('Access', 'rs-acc-col'),
                                        ('Rows', 'rs-num'), ('Row width', 'rs-num'), ('Description', 'rs-desc')],
                         [[f'<code>{hexAddr(m["offset"], digits)}</code>',
                           f'<a href="#{anchors[("mem", m["name"])]}"><code>{esc(m["name"])}</code></a>',
                           memBadge(m['access']), distinct(str(l['depth']) for l in m['layouts']),
                           distinct(f"{l['width']} bits" for l in m['layouts']), esc(m['desc'])] for m in mems])
            parts += ["\n[#memory-summary]\n== Memory summary\n\n", passBlock(msum)]
        parts += ["\n[#instances]\n== Instances\n\n", passBlock(f'<div class="rs-inst">{inst}</div>')]
        if regs:
            parts.append("\n[#registers]\n== Registers\n")
            parts += [self.registerSection(block, r, digits) for r in regs]
        if mems:
            parts.append("\n[#memories]\n== Memories\n")
            parts += [self.memorySection(block, m, digits) for m in mems]
        return ''.join(parts)

    def addressGrid(self, block, obj, stride, count):
        """Each instance's address of one register or memory as a grid of
        chips, the hover title of each giving the instance path and the
        firmware expression; folded away when the block has many instances."""
        windows = block['windows']
        offset = obj['offset']
        if len(windows) == 1:
            fw = firmwareAddress(windows[0], obj)
        elif all(len(w['headerPath']) == 1 for w in windows):
            fw = f"{self.view['baseDefinePattern']} + {obj['define']}"
        else:
            fw = obj['define']
        head = [f'<code>base + {hexAddr(offset, self.offsetDigits(block))}</code>']
        if count is not None:
            head.append(f'element <code>n</code> at <code>+ n × {hexOffset(stride, 1)}</code>, n = 0 to {count - 1}')
            fw += f" + n × {obj['strideDefine']}"
        head.append(f'firmware <code>{esc(fw)}</code>')
        chips = ''.join(
            f'<span class="rs-addr-chip" title="{attr(".".join(w["path"]))}: '
            f'{attr(firmwareAddress(w, obj))}"><span class="rs-addr-inst">{esc(instanceLabel(w))}</span>'
            f'<code>{self.addr(w["base"] + offset)}</code></span>' for w in windows)
        inner = (f'<div class="rs-addr-head">{" <span class=rs-dot>·</span> ".join(head)}</div>'
                 f'<div class="rs-addr-grid">{chips}</div>')
        if len(windows) > DETAILS_ABOVE:
            addrs = [w['base'] + offset for w in windows]
            return (f'<div class="rs-addr"><details><summary>Absolute addresses in {len(windows)} instances '
                    f'(<code>{self.addr(min(addrs))}</code> to <code>{self.addr(max(addrs))}</code>)</summary>'
                    f'{inner}</details></div>')
        return f'<div class="rs-addr"><div class="rs-addr-k">Absolute address</div>{inner}</div>'

    @staticmethod
    def heading(anchor, name, offsetText):
        return (f"\n[#{anchor}]\n=== {adoc(name)}\n\n"
                + passBlock(f'<div class="rs-hoff"><code>{offsetText}</code></div>'))

    @staticmethod
    def layoutOpen(block, obj, layout, chips):
        """A layout of a register or memory, named by the instances (with
        their parameter values) that have it when the block has parameters."""
        paths = ' '.join('.'.join(i['path']) for i in layout['instances'])
        label = (f'<p class="rs-layout-k">At {instancesLabel(layout)}</p>'
                 if any(i['values'] for i in layout['instances']) else '')
        return (f'<div class="rs-layout" data-name="{attr(obj["name"])}" data-instances="{attr(paths)}">{label}'
                + (f'<div class="rs-metaline">{"".join(chips)}</div>' if chips else ''))

    @staticmethod
    def registerChips(r, layout):
        chips = [metaChip('Width', f"{layout['width']} bits"),
                 metaChip('Reset', f'<code>{hexValue(layout["reset"], layout["width"])}</code>')]
        if r['regType'] == 'memory':
            chips.append(metaChip('Rows', f"{layout['depth']}" + (f' <code>{esc(r["depthName"])}</code>'
                                                                 if r['depthName'] != str(layout['depth']) else '')))
        return chips

    def registerSection(self, block, r, digits):
        anchor = self.anchors[block['blockKey']][('reg', r['name'])]
        single = len(r['layouts']) == 1
        items = [badge(r['accessType'])] + (self.registerChips(r, r['layouts'][0]) if single else []) + [
            metaChip('Structure', f'<code>{esc(r["structure"])}</code>')]
        if r['count'] is not None:
            items += [metaChip('Count', f"{r['count']}" + (f' <code>{esc(r["countName"])}</code>'
                                                          if r['countName'] != str(r['count']) else '')),
                      metaChip('Stride', f'<code>{hexOffset(r["stride"], 1)}</code>')]
        notes = ['Parameterizable: the address range is sized for the widest variant.'] if r['isParameterizable'] else []
        sections = []
        for number, layout in enumerate(r['layouts']):
            sections.append(self.layoutOpen(block, r, layout, [] if single else self.registerChips(r, layout))
                            + bitfieldSvg(r, layout, f"bits-{anchor}-{number}")
                            + self.fieldTable(r, layout) + '</div>')
        body = ((f'<p class="rs-desc-p">{esc(r["desc"])}</p>' if r['desc'] else '')
                + ''.join(f'<p class="rs-note">{esc(n)}</p>' for n in notes)
                + f'<div class="rs-metaline">{"".join(items)}</div>' + ''.join(sections)
                + self.addressGrid(block, r, r['stride'], r['count']))
        return self.heading(anchor, r['name'], hexAddr(r['offset'], digits)) + passBlock(f'<div class="rs-reg">{body}</div>')

    @staticmethod
    def fieldTable(r, layout):
        words = registerWords(layout)

        def wordsOf(msb, lsb):
            return ' / '.join(wordOffset(k) for k in range(msb // BUS_BITS, lsb // BUS_BITS - 1, -1))
        seenEnums = dict()
        rows = []
        for f in layout['fields']:
            desc = esc(f['desc'])
            typeClass = ' class="rs-type-enum"' if f['enum'] else ''
            typeCell = f'<code{typeClass}>{breakableName(f["type"])}</code>' if f['type'] else ''
            if f['enum']:
                if f['type'] in seenEnums:
                    resetName = next((e['name'] for e in f['enum'] if e['value'] == f['reset']), None)
                    resetText = breakableName(resetName) if resetName else hexValue(f['reset'], f['width'])
                    desc += (f'<div class="rs-enum rs-enum-ref">Same values as '
                             f'<code>{esc(seenEnums[f["type"]])}</code>; resets to <code>{resetText}</code></div>')
                else:
                    seenEnums[f['type']] = f['name']
                    values = ''.join(
                        f'<tr><td class="rs-enum-v"><code>{hexValue(e["value"], f["width"])}</code></td>'
                        f'<td><code class="rs-enum-name">{breakableName(e["name"])}</code>'
                        + (' <span class="rs-tag">reset</span>' if e['value'] == f['reset'] else '')
                        + f'</td><td>{esc(e["desc"])}</td></tr>' for e in f['enum'])
                    desc += (f'<div class="rs-enum"><div class="rs-enum-k">Values</div>'
                             f'<table><tbody>{values}</tbody></table></div>')
            size = f'<span class="rs-size">{f["width"]}b</span>' if f['width'] > 1 else ''
            nameClass = ' class="rs-reserved"' if f['reserved'] else ''
            rows.append(([f'<code>{wordsOf(f["msb"], f["lsb"])}</code>'] if words > 1 else [])
                        + [f'<code>{fieldBits(f)}</code>{size}',
                           f'<code{nameClass}>{esc(f["name"])}</code>', typeCell,
                           f'<code>{resetValue(f["reset"], f["width"])}</code>', desc])
        if layout['width'] < words * BUS_BITS:
            top = words * BUS_BITS - 1
            span = f"[{top}]" if top == layout['width'] else f"[{top}:{layout['width']}]"
            gap = top - layout['width'] + 1
            size = f'<span class="rs-size">{gap}b</span>' if gap > 1 else ''
            rows.insert(0, ([f'<code>{wordsOf(top, layout["width"])}</code>'] if words > 1 else [])
                        + [f'<code>{span}</code>{size}',
                           '<span class="rs-reserved">reserved</span>', '', '', ''])
        headers = ([('Word', 'rs-words')] if words > 1 else []) + [
            ('Bits', 'rs-bits-col'), ('Field', 'rs-name'), ('Type', 'rs-type'),
            ('Reset', 'rs-reset'), ('Description', 'rs-desc')]
        return table('rs-fields', headers, rows)

    def memorySection(self, block, m, digits):
        anchor = self.anchors[block['blockKey']][('mem', m['name'])]
        end = m['offset'] + m['size'] - 1
        items = [memBadge(m['access']), metaChip('Size', f'<code>{hexAddr(m["size"], 1)}</code> bytes'),
                 metaChip('Row stride', f"{m['rowBytes']} bytes"),
                 metaChip('Structure', f'<code>{esc(m["structure"])}</code>')]
        notes = (['Parameterizable: the address range and the row stride are sized for the widest variant.']
                 if m['isParameterizable'] else [])
        def chips(layout):
            return [metaChip('Rows', f"{layout['depth']}" + (f' <code>{esc(m["depthName"])}</code>'
                                                              if m['depthName'] != str(layout['depth']) else '')),
                    metaChip('Row width', f"{layout['width']} bits")]
        single = len(m['layouts']) == 1
        if single:
            items[1:1] = chips(m['layouts'][0])
        sections = [self.layoutOpen(block, m, layout, [] if single else chips(layout)) + '</div>'
                    for layout in m['layouts']]
        body = ((f'<p class="rs-desc-p">{esc(m["desc"])}</p>' if m['desc'] else '')
                + ''.join(f'<p class="rs-note">{esc(n)}</p>' for n in notes)
                + f'<div class="rs-metaline">{"".join(items)}</div>' + ''.join(sections)
                + self.addressGrid(block, m, None, None))
        return (self.heading(anchor, m['name'], f"{hexAddr(m['offset'], digits)} to {hexAddr(end, digits)}")
                + passBlock(f'<div class="rs-reg">{body}</div>'))

    def playbook(self):
        project = self.view['project']
        component = token(project)
        site = {'title': f"{project} register specification", 'start_page': f"{component}::index.adoc",
                'keys': {'project': project, 'generator': f"arch2code {a2cGlobals.version}"}}
        return (f"site: {json.dumps(site)}\n"
                f"content:\n  edit_url: false\n  sources:\n  - url: .\n    branches: HEAD\n    start_path: docs\n"
                f"ui:\n  bundle:\n    url: {json.dumps(UI_BUNDLE)}\n    snapshot: true\n"
                f"  supplemental_files: ./supplemental-ui\n"
                f"output:\n  dir: ./site\n  clean: true\n")

    def component(self):
        project = self.view['project']
        return (f"name: {token(project)}\ntitle: {json.dumps(project + ' registers')}\nversion: ~\n"
                f"nav:\n- modules/ROOT/nav.adoc\n")


def regSpec(prj, outDir):
    view = prj.getRegSpecView()
    if not view['windows']:
        printError(f"Design '{view['project']}' has no firmware-visible register or memory in its design tree, "
                   f"so there is no register specification to write.")
        exit(warningAndErrorReport())
    if os.path.lexists(outDir) and not os.path.isdir(outDir):
        printError(f"'{outDir}' is a file or a link to no folder, so the register specification cannot be "
                   f"written there. Name an empty or new folder.")
        exit(warningAndErrorReport())
    if os.path.isdir(outDir) and os.listdir(outDir) and not os.path.isfile(os.path.join(outDir, MARKER)):
        printError(f"'{outDir}' holds files that --regspec did not write (it has no {MARKER} file), so the "
                   f"register specification is not written there. Name an empty or new folder.")
        exit(warningAndErrorReport())
    site = RegSpecSite(view)
    docsDir = os.path.join(outDir, 'docs')
    uiDir = os.path.join(outDir, 'supplemental-ui')
    # --regspec rewrites these two folders, so it removes only real folders
    # of its own, never what a link points to.
    for generated in (docsDir, uiDir):
        if os.path.islink(generated) or (os.path.exists(generated) and not os.path.isdir(generated)):
            printError(f"'{generated}' is a link or a file, not a folder --regspec wrote, so it is not removed. "
                       f"Remove it, or name another folder.")
            exit(warningAndErrorReport())
    for generated in (docsDir, uiDir):
        if os.path.isdir(generated):
            shutil.rmtree(generated)
    os.makedirs(os.path.join(docsDir, 'modules', 'ROOT', 'pages', 'blocks'))
    shutil.copytree(UI_DIR, uiDir)
    files = {os.path.join(outDir, MARKER): "Written by arch2code.py --regspec, which rewrites docs/ and "
                                           "supplemental-ui/ here.\n",
             os.path.join(outDir, 'antora-playbook.yml'): site.playbook(),
             os.path.join(docsDir, 'antora.yml'): site.component(),
             os.path.join(docsDir, 'modules', 'ROOT', 'nav.adoc'): site.nav()}
    files.update({os.path.join(docsDir, 'modules', 'ROOT', 'pages', name): text
                  for name, text in site.pages().items()})
    for path, text in files.items():
        with open(path, 'w') as f:
            f.write(text)
