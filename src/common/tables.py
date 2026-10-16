# -*- coding: utf-8 -*-
"""The data table both reports are built out of.

Fifteen tables in hus-2026 and eighteen in laegenhet-2026 are drawn by this
module. They used not to be: each repository had grown its own helper, and the
two had quietly drifted apart -- different padding, a frame on one side and not
the other, and two different ways of striping the rows. Nothing ever broke,
because nothing compares the two reports; the difference was only visible when
they were laid side by side on the desk.

What is fixed here is the geometry, and the order the backgrounds are painted
in. What is not fixed here is anything a reader would recognise as belonging to
one report or the other: the palette is blue-grey in one and green in the
other, and the body fonts differ as well. Those are handed to Tables() once, in
the repository that owns them, and never mentioned at a call site.

The look is hus-2026's, and it is an open one. There is no box around the
table. A hairline between the body rows carries the structure, the header's own
dark background separates it from the body without needing a rule under it, and
the last row ends without one, because a rule under the final row reads as half
a frame that someone forgot to finish.

A row can also be a link to the section that the row is a summary of, which is
what Anchor and LinkTable below are for. Both reports print a ranking table
early and a section per property later, and in a report of a hundred pages the
distance between the two is the whole difference between a table that can be
used and one that can only be read.
"""

from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import Flowable, Paragraph, Table, TableStyle

PAD_V = 3.6       # vertical cell padding, in points
PAD_H = 5         # horizontal cell padding
ROW_RULE = 0.35   # the hairline between two body rows
LEADING = 1.34    # line spacing as a multiple of the font size


class Anchor(Flowable):
    """A named place in the document for a table row to point at.

    Zero height and nothing drawn: all it does is name the page it lands on,
    so that linkRect() somewhere else has somewhere to send the reader. It is
    placed at the top of a section, after the page break, and the jump
    therefore lands on the whole page rather than on a coordinate inside it --
    which is what is wanted here, since every section the rows point at starts
    on a page of its own.

    Given a title, the place is also a top-level entry in the PDF's outline.
    Both reports are a summary, one section per property and a closing list,
    each on pages of its own, and the outline is what lets a reader on a
    screen move between them without the table of contents the reports no
    longer print. Every section is level 0: there is no nesting to show.
    """

    def __init__(self, name, title=None):
        Flowable.__init__(self)
        self.name = name
        self.title = title
        self.width = self.height = 0

    def wrap(self, availWidth, availHeight):
        return 0, 0

    def draw(self):
        self.canv.bookmarkPage(self.name)
        if self.title:
            self.canv.addOutlineEntry(self.title, self.name, level=0)
            self.canv.showOutline()


class LinkTable(Table):
    """A Table whose rows can be links to an Anchor elsewhere in the document.

    The whole row is the click target and not only the text in it, which is
    why this is a link rectangle drawn over the row and not an <a> around the
    cell contents: a summary row is read as one line, and half of it being
    dead would read as a bug.

    The destination travels on the Paragraph in the row's first cell rather
    than in a table of row numbers, because a long table splits across pages
    and ReportLab builds each part as a new instance of this class with a
    slice of the same cell contents. A row number would mean one thing before
    the split and another after it; the Paragraph is the same object wherever
    it ends up.
    """

    @staticmethod
    def _dest(cell):
        """The destination on a cell, which by draw time is wrapped.

        A cell holding a Flowable is repacked during layout into a tuple of
        flowables, so the Paragraph the destination was written on is no
        longer the cell itself but sits inside it.
        """
        dest = getattr(cell, "_row_dest", None)
        if dest:
            return dest
        for part in (cell if isinstance(cell, (list, tuple)) else ()):
            dest = getattr(part, "_row_dest", None)
            if dest:
                return dest
        return None

    def draw(self):
        Table.draw(self)
        # _rowpositions[i] is the top of row i and [i+1] its bottom, both
        # relative to the table's own origin -- the same coordinates the cell
        # backgrounds are painted in, and the ones linkRect(relative=1) wants.
        for i, row in enumerate(self._cellvalues):
            dest = self._dest(row[0]) if row else None
            if dest:
                self.canv.linkRect("", dest,
                                   (0, self._rowpositions[i + 1],
                                    self._width, self._rowpositions[i]),
                                   relative=1, thickness=0)


class Tables(object):
    """A table maker bound to one report's palette and cell styles.

    cell, damped and head are ParagraphStyles: the ordinary body cell, the
    toned-down body cell for a row that can no longer be acted on, and the
    header cell. accent is the header background, zebra the tint on every
    other body row, damped_bg the background behind a toned-down row, and rule
    the colour of the hairline between rows.

    escape is applied to every cell that arrives as a plain string. hus-2026
    passes RT(), which repairs a bare ampersand and normalises the exotic
    spaces the sources are full of while leaving <b> and <br/> alone;
    laegenhet-2026 has no such function and takes the default.

    halign is where a table sits in the frame, and the two reports want
    different things because their tables are cut to different widths.
    hus-2026's add up to the full frame and are pinned LEFT so that the odd
    point of rounding hangs off the right margin rather than being shared
    between both. laegenhet-2026's several times add up to 98 % of it, and
    those are meant to be centred, which is ReportLab's own default.
    """

    def __init__(self, cell, damped, head, accent, zebra, damped_bg, rule,
                 escape=str, halign=None):
        self.cell = cell
        self.damped = damped
        self.head = head
        self.accent = accent
        self.zebra = zebra
        self.damped_bg = damped_bg
        self.rule = rule
        self.escape = escape
        self.halign = halign
        self._sized = {}

    def _styles(self, fontsize):
        """The three cell styles at a given size, built once per size.

        A table that has to fit eleven columns across the page asks for a
        smaller size than the default. The leading follows the size: left at
        the default it would keep the spacing of text that is no longer there,
        and the rows would look airier the smaller the type got.
        """
        if fontsize is None:
            return self.cell, self.damped, self.head
        if fontsize not in self._sized:
            self._sized[fontsize] = tuple(
                ParagraphStyle("%s@%s" % (s.name, fontsize), parent=s,
                               fontSize=fontsize, leading=fontsize * LEADING)
                for s in (self.cell, self.damped, self.head))
        return self._sized[fontsize]

    def table(self, rows, widths, align=None, fontsize=None, damp=(), links=None):
        """rows[0] is the header row and the rest is the body.

        align maps a column index to a ReportLab alignment name and reaches the
        body only -- the header stays left, over a right-aligned column as over
        any other. damp is the body-row indices (0-based, the header not
        counted) to tone down.

        links maps a body-row index, counted the same way, to the name of an
        Anchor() elsewhere in the document; the whole row then becomes a link
        to it. Nothing about the row changes visually -- a summary table that
        underlined half its cells would read as a web page, and the rows are
        still meant to be read on paper.

        A cell may be a ready-made Paragraph, in which case it is placed as it
        is; anything else is turned into one here. The toning of a damped row
        therefore only reaches the strings: TEXTCOLOR in a table style does not
        bite on a Paragraph -- it would have looked like it worked while doing
        nothing -- so a caller that builds its own Paragraphs has to tone them
        itself.
        """
        cell, damped, head = self._styles(fontsize)
        toned = set(damp)
        data = []
        for i, row in enumerate(rows):
            style = head if i == 0 else (damped if i - 1 in toned else cell)
            data.append([c if isinstance(c, Flowable)
                         else Paragraph(self.escape(c), style) for c in row])
        for i, dest in (links or {}).items():
            if data[i + 1]:
                data[i + 1][0]._row_dest = dest
        t = LinkTable(data, colWidths=widths, repeatRows=1,
                      **({"hAlign": self.halign} if self.halign else {}))
        cmds = [
            ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ("LEFTPADDING", (0, 0), (-1, -1), PAD_H),
            ("RIGHTPADDING", (0, 0), (-1, -1), PAD_H),
            ("TOPPADDING", (0, 0), (-1, -1), PAD_V),
            ("BOTTOMPADDING", (0, 0), (-1, -1), PAD_V),
            ("LINEBELOW", (0, 1), (-1, -2), ROW_RULE, self.rule),
            ("BACKGROUND", (0, 0), (-1, 0), self.accent),
        ]
        # Every other body row gets a tint, one BACKGROUND per row rather than
        # a ROWBACKGROUNDS over the lot. ROWBACKGROUNDS cycles a fixed list of
        # colours across every row and has no way to leave one alone, so it has
        # to paint the untinted rows white in order to skip them. Painting only
        # the rows that are actually tinted is the same picture with half the
        # instructions, and it leaves the damped rows below as a plain override
        # rather than a third layer.
        for i in range(2, len(data), 2):
            cmds.append(("BACKGROUND", (0, i), (-1, i), self.zebra))
        for col, how in (align or {}).items():
            cmds.append(("ALIGN", (col, 1), (col, -1), how))
        # Last, so that it beats the zebra. A toned-down row should look the
        # same wherever in the table it happens to land.
        for i in toned:
            cmds.append(("BACKGROUND", (0, i + 1), (-1, i + 1), self.damped_bg))
        t.setStyle(TableStyle(cmds))
        return t
