"""Build cv/Md_Soad_Solaiman_CV.docx from cv/cv.html so both stay identical in content."""
import sys
from html.parser import HTMLParser
from docx import Document
from docx.shared import Pt, Mm, RGBColor
from docx.enum.text import WD_TAB_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

SRC, OUT = sys.argv[1], sys.argv[2]
ACCENT = RGBColor(0x1D, 0x4E, 0xD8)
SLATE = RGBColor(0x4A, 0x5A, 0x70)
INK = RGBColor(0x0E, 0x1B, 0x2C)


class Block:
    def __init__(self, kind):
        self.kind = kind      # h1, tagline, contact, h2, h3, org, li, p, skill
        self.runs = []        # (text, bold, italic, href, slate)
        self.date = None


class P(HTMLParser):
    def __init__(self):
        super().__init__()
        self.blocks, self.cur = [], None
        self.bold = self.ital = 0
        self.href = None
        self.slate = 0
        self.in_date = False
        self.list_class = None
        self.stack = []

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        cls = a.get('class', '')
        self.stack.append((tag, cls))
        if tag == 'h1': self.cur = Block('h1')
        elif tag == 'h2': self.cur = Block('h2')
        elif tag == 'h3': self.cur = Block('h3')
        elif tag == 'p':
            kind = {'tagline': 'tagline', 'contact': 'contact', 'org': 'org'}.get(cls, 'p')
            self.cur = Block(kind)
        elif tag == 'ul': self.list_class = cls
        elif tag == 'li': self.cur = Block('skill' if self.list_class in ('skills',) else 'li')
        elif tag == 'strong': self.bold += 1
        elif tag == 'em': self.ital += 1
        elif tag == 'a': self.href = a.get('href')
        elif tag == 'span' and cls == 'date': self.in_date = True
        elif tag == 'span' and cls == 'role': self.slate += 1
        if tag in ('h1', 'h2', 'h3', 'p', 'li'):
            self.blocks.append(self.cur)

    def handle_endtag(self, tag):
        tag_, cls = self.stack.pop() if self.stack else (tag, '')
        if tag == 'strong': self.bold -= 1
        elif tag == 'em': self.ital -= 1
        elif tag == 'a': self.href = None
        elif tag == 'span' and cls == 'date': self.in_date = False
        elif tag == 'span' and cls == 'role': self.slate -= 1
        elif tag in ('h1', 'h2', 'p', 'li'): self.cur = None
        elif tag == 'div' and cls == 'entry-head': self.cur = None
        elif tag == 'h3': pass  # date follows h3 inside entry-head

    def handle_data(self, data):
        if self.cur is None:
            return
        text = ' '.join(data.split())
        if not text:
            if data and self.cur.runs and data.isspace():
                self.cur.runs.append((' ', False, False, None, False))
            return
        if data[:1].isspace() and self.cur.runs: text = ' ' + text
        if data[-1:].isspace(): text = text + ' '
        if self.in_date:
            self.cur.date = text.strip()
        else:
            self.cur.runs.append((text, self.bold > 0, self.ital > 0, self.href, self.slate > 0))


def add_hyperlink(par, url, text, size, color=None, bold=False, italic=False):
    part = par.part
    r_id = part.relate_to(url, 'http://schemas.openxmlformats.org/officeDocument/2006/relationships/hyperlink', is_external=True)
    h = OxmlElement('w:hyperlink'); h.set(qn('r:id'), r_id)
    r = OxmlElement('w:r'); rpr = OxmlElement('w:rPr')
    f = OxmlElement('w:rFonts')
    for k in ('w:ascii', 'w:hAnsi', 'w:cs'): f.set(qn(k), 'Calibri')
    rpr.append(f)
    if bold: rpr.append(OxmlElement('w:b'))
    if italic: rpr.append(OxmlElement('w:i'))
    c = OxmlElement('w:color'); c.set(qn('w:val'), str(color or '1D4ED8')); rpr.append(c)
    sz = OxmlElement('w:sz'); sz.set(qn('w:val'), str(int(size * 2))); rpr.append(sz)
    r.append(rpr)
    t = OxmlElement('w:t'); t.text = text; t.set(qn('xml:space'), 'preserve'); r.append(t)
    h.append(r); par._p.append(h)


def bottom_border(par, color='D5DCE8', sz=6):
    ppr = par._p.get_or_add_pPr()
    bdr = OxmlElement('w:pBdr'); b = OxmlElement('w:bottom')
    b.set(qn('w:val'), 'single'); b.set(qn('w:sz'), str(sz)); b.set(qn('w:space'), '1'); b.set(qn('w:color'), color)
    bdr.append(b); ppr.append(bdr)


def write_runs(par, runs, size, color=None):
    for text, bold, ital, href, slate in runs:
        if href and not href.startswith('#'):
            add_hyperlink(par, href, text, size, color='1D4ED8' if color is None else '4A5A70', bold=bold, italic=ital)
            continue
        r = par.add_run(text)
        r.bold, r.italic = bold, ital
        r.font.size = Pt(size)
        if slate: r.font.color.rgb = SLATE
        elif color is not None: r.font.color.rgb = color


def main():
    p = P(); p.feed(open(SRC, encoding='utf-8').read())
    doc = Document()
    sec = doc.sections[0]
    sec.page_width, sec.page_height = Mm(210), Mm(297)
    sec.left_margin = sec.right_margin = Mm(16)
    sec.top_margin, sec.bottom_margin = Mm(15), Mm(14)
    text_width = Mm(210 - 32)

    st = doc.styles['Normal']
    st.font.name = 'Calibri'; st.font.size = Pt(10.5); st.font.color.rgb = INK
    st.element.rPr.rFonts.set(qn('w:eastAsia'), 'Calibri')
    st.paragraph_format.space_after = Pt(1.5)
    st.paragraph_format.line_spacing = 1.05

    doc.core_properties.author = 'Md Soad Solaiman'
    doc.core_properties.title = 'Md Soad Solaiman CV'

    for b in p.blocks:
        if not b.runs and not b.date:
            continue
        if b.kind == 'h1':
            par = doc.add_paragraph(); par.paragraph_format.space_after = Pt(0)
            r = par.add_run(''.join(x[0] for x in b.runs).strip()); r.bold = True; r.font.size = Pt(22); r.font.color.rgb = ACCENT
        elif b.kind == 'tagline':
            par = doc.add_paragraph(); write_runs(par, b.runs, 11); par.runs[0].bold = True
        elif b.kind == 'contact':
            par = doc.add_paragraph(); par.paragraph_format.space_after = Pt(4)
            write_runs(par, b.runs, 9.5, color=SLATE)
            bottom_border(par, '1D4ED8', 8)
        elif b.kind == 'h2':
            par = doc.add_heading(level=1)
            par.paragraph_format.space_before = Pt(9); par.paragraph_format.space_after = Pt(3)
            par.paragraph_format.keep_with_next = True
            r = par.add_run(''.join(x[0] for x in b.runs).strip())
            r.font.size = Pt(12.5); r.bold = True; r.font.color.rgb = ACCENT; r.font.name = 'Calibri'
            r._element.rPr.rFonts.set(qn('w:asciiTheme'), '');
            bottom_border(par)
        elif b.kind == 'h3':
            par = doc.add_paragraph(); par.paragraph_format.space_before = Pt(4)
            par.paragraph_format.keep_with_next = True
            par.paragraph_format.tab_stops.add_tab_stop(text_width, WD_TAB_ALIGNMENT.RIGHT)
            runs = [(t.rstrip() if i == len(b.runs) - 1 else t, True if not s else False, it, h, s) for i, (t, bo, it, h, s) in enumerate(b.runs)]
            write_runs(par, runs, 10.5)
            if b.date:
                r = par.add_run('\t' + b.date); r.font.size = Pt(9.5); r.font.color.rgb = SLATE
        elif b.kind == 'org':
            par = doc.add_paragraph(); par.paragraph_format.keep_with_next = True
            write_runs(par, b.runs, 10, color=SLATE)
        elif b.kind == 'skill':
            par = doc.add_paragraph(); par.paragraph_format.space_after = Pt(2.5)
            write_runs(par, b.runs, 10.5)
        elif b.kind == 'li':
            par = doc.add_paragraph(style='List Bullet')
            par.paragraph_format.space_after = Pt(1.5)
            write_runs(par, b.runs, 10.5)
        else:
            par = doc.add_paragraph(); write_runs(par, b.runs, 10.5)
    doc.save(OUT)
    print('saved', OUT, len(p.blocks), 'blocks')


if __name__ == '__main__':
    main()
