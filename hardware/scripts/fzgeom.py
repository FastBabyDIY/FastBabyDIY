"""Connector centres of Fritzing breadboard SVGs, in scene pixels (Fritzing: 90 px per inch)."""
import re, xml.etree.ElementTree as ET
from svgelements import SVG, Shape, Group

DPI = 90.0


def svg_size_in(path):
    head = open(path, encoding='utf-8', errors='ignore').read(4000)
    root = re.search(r'<svg[^>]*>', head, re.S).group(0)
    def attr(n):
        m = re.search(r'\s%s="([^"]*)"' % n, root)
        return m.group(1) if m else None
    w, h, vb = attr('width'), attr('height'), attr('viewBox')
    illustrator = 'Illustrator' in head
    def to_in(v):
        m = re.match(r'([\d.]+)\s*(in|mm|cm|px|pt)?', v)
        num, u = float(m.group(1)), m.group(2)
        if u == 'in': return num
        if u == 'mm': return num / 25.4
        if u == 'cm': return num / 2.54
        if u == 'pt': return num / 72
        return num / (72 if illustrator else 90)
    vbw, vbh = (float(x) for x in vb.split()[2:4]) if vb else (None, None)
    win, hin = to_in(w), to_in(h)
    if vbw is None:
        vbw, vbh = float(re.match(r'[\d.]+', w).group(0)), float(re.match(r'[\d.]+', h).group(0))
    return win, hin, vbw, vbh


def connector_centres(path, ids):
    """Return {svgId: (x_px, y_px)} relative to the part's top-left, plus size (w_px, h_px)."""
    win, hin, vbw, vbh = svg_size_in(path)
    sx, sy = win * DPI / vbw, hin * DPI / vbh
    doc = SVG.parse(path, reify=True, ppi=96)
    k = float(doc.width) / vbw if doc.width else 1.0   # svgelements user units -> viewBox units
    out = {}
    want = set(ids)
    for el in doc.elements():
        i = getattr(el, 'id', None)
        if i in want and i not in out:
            bb = el.bbox()
            if bb is None:
                continue
            x0, y0, x1, y1 = bb
            # svgelements applies viewBox -> user units at given width/height = vb, so units are viewBox units
            out[i] = ((x0 + x1) / 2 / k * sx, (y0 + y1) / 2 / k * sy)
    return out, (win * DPI, hin * DPI)


def fzp_info(fzp_path):
    r = ET.parse(fzp_path).getroot()
    lay = r.find('views/breadboardView/layers')
    img = lay.get('image')
    layer = lay.find('layer').get('layerId')
    conns = {}
    for c in r.iter('connector'):
        p = c.find('views/breadboardView/p')
        if p is not None:
            conns[c.get('id')] = (c.get('name'), p.get('svgId'))
    return r.get('moduleId'), img, layer, conns
