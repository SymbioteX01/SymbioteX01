"""Unified lookup table for all 5x7 bitmap glyphs."""
from pixel_studio.fonts.glyphs import glyph_a as _glyph_a
from pixel_studio.fonts.glyphs import glyph_b as _glyph_b
from pixel_studio.fonts.glyphs import glyph_c as _glyph_c
from pixel_studio.fonts.glyphs import glyph_d as _glyph_d
from pixel_studio.fonts.glyphs import glyph_e as _glyph_e
from pixel_studio.fonts.glyphs import glyph_f as _glyph_f
from pixel_studio.fonts.glyphs import glyph_g as _glyph_g
from pixel_studio.fonts.glyphs import glyph_h as _glyph_h
from pixel_studio.fonts.glyphs import glyph_i as _glyph_i
from pixel_studio.fonts.glyphs import glyph_j as _glyph_j
from pixel_studio.fonts.glyphs import glyph_k as _glyph_k
from pixel_studio.fonts.glyphs import glyph_l as _glyph_l
from pixel_studio.fonts.glyphs import glyph_m as _glyph_m
from pixel_studio.fonts.glyphs import glyph_n as _glyph_n
from pixel_studio.fonts.glyphs import glyph_o as _glyph_o
from pixel_studio.fonts.glyphs import glyph_p as _glyph_p
from pixel_studio.fonts.glyphs import glyph_q as _glyph_q
from pixel_studio.fonts.glyphs import glyph_r as _glyph_r
from pixel_studio.fonts.glyphs import glyph_s as _glyph_s
from pixel_studio.fonts.glyphs import glyph_t as _glyph_t
from pixel_studio.fonts.glyphs import glyph_u as _glyph_u
from pixel_studio.fonts.glyphs import glyph_v as _glyph_v
from pixel_studio.fonts.glyphs import glyph_w as _glyph_w
from pixel_studio.fonts.glyphs import glyph_x as _glyph_x
from pixel_studio.fonts.glyphs import glyph_y as _glyph_y
from pixel_studio.fonts.glyphs import glyph_z as _glyph_z
from pixel_studio.fonts.glyphs import glyph_0 as _glyph_0
from pixel_studio.fonts.glyphs import glyph_1 as _glyph_1
from pixel_studio.fonts.glyphs import glyph_2 as _glyph_2
from pixel_studio.fonts.glyphs import glyph_3 as _glyph_3
from pixel_studio.fonts.glyphs import glyph_4 as _glyph_4
from pixel_studio.fonts.glyphs import glyph_5 as _glyph_5
from pixel_studio.fonts.glyphs import glyph_6 as _glyph_6
from pixel_studio.fonts.glyphs import glyph_7 as _glyph_7
from pixel_studio.fonts.glyphs import glyph_8 as _glyph_8
from pixel_studio.fonts.glyphs import glyph_9 as _glyph_9
from pixel_studio.fonts.glyphs import sym_space as _sym_space
from pixel_studio.fonts.glyphs import sym_underscore as _sym_underscore
from pixel_studio.fonts.glyphs import sym_hyphen as _sym_hyphen
from pixel_studio.fonts.glyphs import sym_dot as _sym_dot
from pixel_studio.fonts.glyphs import sym_colon as _sym_colon
from pixel_studio.fonts.glyphs import sym_semicolon as _sym_semicolon
from pixel_studio.fonts.glyphs import sym_comma as _sym_comma
from pixel_studio.fonts.glyphs import sym_gt as _sym_gt
from pixel_studio.fonts.glyphs import sym_lt as _sym_lt
from pixel_studio.fonts.glyphs import sym_slash as _sym_slash
from pixel_studio.fonts.glyphs import sym_hash as _sym_hash
from pixel_studio.fonts.glyphs import sym_plus as _sym_plus
from pixel_studio.fonts.glyphs import sym_star as _sym_star
from pixel_studio.fonts.glyphs import sym_bang as _sym_bang
from pixel_studio.fonts.glyphs import sym_question as _sym_question
from pixel_studio.fonts.glyphs import sym_lparen as _sym_lparen
from pixel_studio.fonts.glyphs import sym_rparen as _sym_rparen
from pixel_studio.fonts.glyphs import sym_lbracket as _sym_lbracket
from pixel_studio.fonts.glyphs import sym_rbracket as _sym_rbracket
from pixel_studio.fonts.glyphs import sym_dollar as _sym_dollar
from pixel_studio.fonts.glyphs import sym_amp as _sym_amp
from pixel_studio.fonts.glyphs import sym_apos as _sym_apos
from pixel_studio.fonts.glyphs import sym_quote as _sym_quote
from pixel_studio.fonts.glyphs import sym_percent as _sym_percent
from pixel_studio.fonts.glyphs import sym_equals as _sym_equals

GLYPH_MAP: dict[str, tuple[str, ...]] = {
    _glyph_a.CHAR: _glyph_a.ROWS,
    _glyph_b.CHAR: _glyph_b.ROWS,
    _glyph_c.CHAR: _glyph_c.ROWS,
    _glyph_d.CHAR: _glyph_d.ROWS,
    _glyph_e.CHAR: _glyph_e.ROWS,
    _glyph_f.CHAR: _glyph_f.ROWS,
    _glyph_g.CHAR: _glyph_g.ROWS,
    _glyph_h.CHAR: _glyph_h.ROWS,
    _glyph_i.CHAR: _glyph_i.ROWS,
    _glyph_j.CHAR: _glyph_j.ROWS,
    _glyph_k.CHAR: _glyph_k.ROWS,
    _glyph_l.CHAR: _glyph_l.ROWS,
    _glyph_m.CHAR: _glyph_m.ROWS,
    _glyph_n.CHAR: _glyph_n.ROWS,
    _glyph_o.CHAR: _glyph_o.ROWS,
    _glyph_p.CHAR: _glyph_p.ROWS,
    _glyph_q.CHAR: _glyph_q.ROWS,
    _glyph_r.CHAR: _glyph_r.ROWS,
    _glyph_s.CHAR: _glyph_s.ROWS,
    _glyph_t.CHAR: _glyph_t.ROWS,
    _glyph_u.CHAR: _glyph_u.ROWS,
    _glyph_v.CHAR: _glyph_v.ROWS,
    _glyph_w.CHAR: _glyph_w.ROWS,
    _glyph_x.CHAR: _glyph_x.ROWS,
    _glyph_y.CHAR: _glyph_y.ROWS,
    _glyph_z.CHAR: _glyph_z.ROWS,
    _glyph_0.CHAR: _glyph_0.ROWS,
    _glyph_1.CHAR: _glyph_1.ROWS,
    _glyph_2.CHAR: _glyph_2.ROWS,
    _glyph_3.CHAR: _glyph_3.ROWS,
    _glyph_4.CHAR: _glyph_4.ROWS,
    _glyph_5.CHAR: _glyph_5.ROWS,
    _glyph_6.CHAR: _glyph_6.ROWS,
    _glyph_7.CHAR: _glyph_7.ROWS,
    _glyph_8.CHAR: _glyph_8.ROWS,
    _glyph_9.CHAR: _glyph_9.ROWS,
    _sym_space.CHAR: _sym_space.ROWS,
    _sym_underscore.CHAR: _sym_underscore.ROWS,
    _sym_hyphen.CHAR: _sym_hyphen.ROWS,
    _sym_dot.CHAR: _sym_dot.ROWS,
    _sym_colon.CHAR: _sym_colon.ROWS,
    _sym_semicolon.CHAR: _sym_semicolon.ROWS,
    _sym_comma.CHAR: _sym_comma.ROWS,
    _sym_gt.CHAR: _sym_gt.ROWS,
    _sym_lt.CHAR: _sym_lt.ROWS,
    _sym_slash.CHAR: _sym_slash.ROWS,
    _sym_hash.CHAR: _sym_hash.ROWS,
    _sym_plus.CHAR: _sym_plus.ROWS,
    _sym_star.CHAR: _sym_star.ROWS,
    _sym_bang.CHAR: _sym_bang.ROWS,
    _sym_question.CHAR: _sym_question.ROWS,
    _sym_lparen.CHAR: _sym_lparen.ROWS,
    _sym_rparen.CHAR: _sym_rparen.ROWS,
    _sym_lbracket.CHAR: _sym_lbracket.ROWS,
    _sym_rbracket.CHAR: _sym_rbracket.ROWS,
    _sym_dollar.CHAR: _sym_dollar.ROWS,
    _sym_amp.CHAR: _sym_amp.ROWS,
    _sym_apos.CHAR: _sym_apos.ROWS,
    _sym_quote.CHAR: _sym_quote.ROWS,
    _sym_percent.CHAR: _sym_percent.ROWS,
    _sym_equals.CHAR: _sym_equals.ROWS,
}

def get_glyph(ch: str) -> tuple[str, ...]:
    if ch in GLYPH_MAP:
        return GLYPH_MAP[ch]
    upper = ch.upper()
    if upper in GLYPH_MAP:
        return GLYPH_MAP[upper]
    return GLYPH_MAP["?"]
