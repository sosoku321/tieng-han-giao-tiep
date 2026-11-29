"""
Script tạo file PowerPoint Bai_05_Chapter5.pptx từ slides_md/slide_05_chapter5.md
Tuân thủ nghiêm ngặt SLIDE_RULES.md và đồng bộ phong cách với scripts/build_00_hangeul.py:
- Widescreen 16:9 (13.333" x 7.5")
- Bảng màu: Nền content #FAF8F5, Nền cover #2B5B6C, Chữ chính #2D3142, Nhấn 1 #1F4E5F, Nhấn 2 #C84B31, Hộp mẹo/hội thoại #F4EFE6 / #EAF2F4
- Tách riêng Font theo ngôn ngữ:
  + Tiếng Việt, số & ký hiệu Latin: Arial (run.font.name = "Arial")
  + Tiếng Hàn (Hangeul): Malgun Gothic (qua thuộc tính XML a:ea và tách run chữ Hàn)
- Không chèn khung ảnh chờ/placeholder
- Toàn bộ "Ghi chú giảng viên" đưa vào Speaker Notes (notes_slide)
"""

import os
import pptx
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE
from pptx.oxml import parse_xml

# --- BẢNG MÀU CHUẨN SLIDE_RULES.md ---
COLOR_BG_CONTENT = RGBColor(250, 248, 245)      # #FAF8F5 Trắng kem giấy sách
COLOR_BG_COVER = RGBColor(43, 91, 108)          # #2B5B6C Xanh cổ vịt trầm
COLOR_COVER_ACCENT = RGBColor(224, 159, 62)     # #E09F3E Vàng đất ấm
COLOR_COVER_TEXT = RGBColor(250, 248, 245)      # #FAF8F5 Trắng kem
COLOR_PRIMARY_TEXT = RGBColor(45, 49, 66)       # #2D3142 Xám than chì đậm
COLOR_ACCENT_1 = RGBColor(31, 78, 95)           # #1F4E5F Xanh cổ vịt đậm (Tiếng Hàn & công thức)
COLOR_ACCENT_2 = RGBColor(200, 75, 49)          # #C84B31 Đỏ gạch ấm (Lưu ý, phát âm)
COLOR_TIP_BG = RGBColor(244, 239, 230)          # #F4EFE6 Vàng kem nhạt
COLOR_MINT_BG = RGBColor(234, 242, 244)         # #EAF2F4 Xanh bạc hà rất nhạt
COLOR_LINE = RGBColor(214, 207, 199)            # #D6CFC7 Kẻ ngang tiêu đề
COLOR_TABLE_BORDER = "DCD6CE"                   # #DCD6CE Kẻ bảng
COLOR_TABLE_HEADER_BG = RGBColor(230, 224, 214) # #E6E0D6 Nền tiêu đề bảng

# --- QUY CHUẨN FONT THEO MỤC 4 ---
FONT_LATIN = "Arial"          # Tiếng Việt & ký hiệu Latin
FONT_KR = "Malgun Gothic"     # Tiếng Hàn (Hangeul)

# --- KÍCH THƯỚC VÀ LỀ ---
SLIDE_WIDTH = Inches(13.333)
SLIDE_HEIGHT = Inches(7.5)
MARGIN_LEFT = Inches(0.8)
MARGIN_RIGHT = Inches(0.8)
CONTENT_WIDTH = Inches(11.733)  # 13.333 - 1.6


def is_korean_char(char):
    """Kiểm tra một ký tự có thuộc dải mã Unicode tiếng Hàn hay không."""
    code = ord(char)
    return (
        (0xAC00 <= code <= 0xD7AF) or  # Hangul Syllables
        (0x1100 <= code <= 0x11FF) or  # Hangul Jamo
        (0x3130 <= code <= 0x318F) or  # Hangul Compatibility Jamo
        (0xA960 <= code <= 0xA97F) or  # Hangul Jamo Extended-A
        (0xD7B0 <= code <= 0xD7FF)     # Hangul Jamo Extended-B
    )


def is_pure_korean(text):
    """Kiểm tra chuỗi có chứa chữ Hàn và không chứa ký tự chữ cái Latin hay không."""
    has_kr = any(is_korean_char(c) for c in text)
    has_lat = any(('a' <= c.lower() <= 'z') for c in text)
    return has_kr and not has_lat


def set_run_fonts(run, is_korean=False):
    """
    Thiết lập font chữ chuẩn theo Mục 4:
    - Tiếng Việt & Latin: Arial
    - Tiếng Hàn: Malgun Gothic (qua a:ea trong XML và tên font)
    """
    target_font = FONT_KR if is_korean else FONT_LATIN
    run.font.name = target_font

    rPr = run._r.get_or_add_rPr()

    latin_elem = rPr.find('{http://schemas.openxmlformats.org/drawingml/2006/main}latin')
    if latin_elem is None:
        latin_elem = parse_xml(
            f'<a:latin xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" typeface="{target_font}"/>'
        )
        rPr.append(latin_elem)
    else:
        latin_elem.set('typeface', target_font)

    ea_elem = rPr.find('{http://schemas.openxmlformats.org/drawingml/2006/main}ea')
    if ea_elem is None:
        ea_elem = parse_xml(
            f'<a:ea xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" typeface="{FONT_KR}"/>'
        )
        latin_elem.addnext(ea_elem)
    else:
        ea_elem.set('typeface', FONT_KR)


def set_p_text(p, text, font_size=None, bold=False, color=None, is_korean=False):
    """Gán text cho paragraph đồng thời thiết lập font Arial/Malgun Gothic."""
    p.text = text
    if len(p.runs) > 0:
        r = p.runs[0]
        set_run_fonts(r, is_korean=is_korean)
        if font_size:
            r.font.size = font_size
        if bold is not None:
            r.font.bold = bold
        if color:
            r.font.color.rgb = color


def add_styled_run(p, text, size, color=COLOR_PRIMARY_TEXT, bold=False, italic=False, is_korean=None):
    """Thêm run có định dạng đầy đủ font, màu, kích thước."""
    r = p.add_run()
    r.text = text
    if is_korean is None:
        is_korean = is_pure_korean(text)
    set_run_fonts(r, is_korean=is_korean)
    r.font.size = size
    r.font.bold = bold
    r.font.italic = italic
    r.font.color.rgb = color
    return r


def set_cell_border(cell, top=None, bottom=None, left=None, right=None):
    """Thiết lập đường viền tối giản cho ô trong bảng (chỉ đường kẻ ngang)."""
    tcPr = cell._tc.get_or_add_tcPr()
    for border_name in ['lnL', 'lnR', 'lnT', 'lnB']:
        existing = tcPr.find(f'{{http://schemas.openxmlformats.org/drawingml/2006/main}}{border_name}')
        if existing is not None:
            tcPr.remove(existing)

    borders = {'lnT': top, 'lnB': bottom, 'lnL': left, 'lnR': right}
    for b_name, b_val in borders.items():
        if b_val is None:
            tcPr.append(parse_xml(f'<a:{b_name} xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main"><a:noFill/></a:{b_name}>'))
        else:
            color_hex, width = b_val
            tcPr.append(parse_xml(
                f'<a:{b_name} xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" w="{width}" cmpd="s">'
                f'<a:solidFill><a:srgbClr val="{color_hex}"/></a:solidFill></a:{b_name}>'
            ))


def add_speaker_note(slide, note_text):
    """Đưa toàn bộ ghi chú giảng viên vào Speaker Notes."""
    if note_text and note_text.strip():
        notes_slide = slide.notes_slide
        tf = notes_slide.notes_text_frame
        tf.text = note_text.strip()


def create_cover_slide(prs, title_text, subtitle_text, topics, speaker_note=""):
    """Tạo trang bìa Buổi học chuẩn SLIDE_RULES.md."""
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    slide.background.fill.solid()
    slide.background.fill.fore_color.rgb = COLOR_BG_COVER

    accent_bar = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE,
        MARGIN_LEFT, Inches(1.2), Inches(0.9), Inches(0.08)
    )
    accent_bar.fill.solid()
    accent_bar.fill.fore_color.rgb = COLOR_COVER_ACCENT
    accent_bar.line.fill.background()

    tag_box = slide.shapes.add_textbox(MARGIN_LEFT, Inches(1.4), CONTENT_WIDTH, Inches(0.45))
    tf_tag = tag_box.text_frame
    tf_tag.word_wrap = True
    p_tag = tf_tag.paragraphs[0]
    set_p_text(p_tag, "GIÁO TRÌNH TIẾNG HÀN THỰC HÀNH 1 (TRANG 106 – 113)", font_size=Pt(16), bold=True, color=COLOR_COVER_ACCENT)

    title_box = slide.shapes.add_textbox(MARGIN_LEFT, Inches(1.95), CONTENT_WIDTH, Inches(1.0))
    tf_title = title_box.text_frame
    tf_title.word_wrap = True
    p_title = tf_title.paragraphs[0]
    set_p_text(p_title, title_text, font_size=Pt(36), bold=True, color=COLOR_COVER_TEXT)

    sub_box = slide.shapes.add_textbox(MARGIN_LEFT, Inches(3.05), CONTENT_WIDTH, Inches(0.55))
    tf_sub = sub_box.text_frame
    tf_sub.word_wrap = True
    p_sub = tf_sub.paragraphs[0]
    set_p_text(p_sub, subtitle_text.upper(), font_size=Pt(20), bold=True, color=COLOR_COVER_ACCENT)

    div_line = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE,
        MARGIN_LEFT, Inches(3.75), Inches(8.5), Inches(0.02)
    )
    div_line.fill.solid()
    div_line.fill.fore_color.rgb = COLOR_LINE
    div_line.line.fill.background()

    content_box = slide.shapes.add_textbox(MARGIN_LEFT, Inches(3.95), CONTENT_WIDTH, Inches(2.9))
    tf_content = content_box.text_frame
    tf_content.word_wrap = True

    p_head = tf_content.paragraphs[0]
    set_p_text(p_head, "Nội dung trọng tâm buổi học:", font_size=Pt(20), bold=True, color=COLOR_COVER_TEXT)
    p_head.space_after = Pt(10)

    for topic in topics:
        p_item = tf_content.add_paragraph()
        set_p_text(p_item, f"•  {topic}", font_size=Pt(19), bold=False, color=COLOR_COVER_TEXT)
        p_item.line_spacing = 1.28
        p_item.space_after = Pt(6)

    add_speaker_note(slide, speaker_note)
    return slide


def create_content_slide_base(prs, title_text, speaker_note=""):
    """Tạo slide nội dung chuẩn với Header 26pt và đường gạch ngang mảnh #D6CFC7."""
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    slide.background.fill.solid()
    slide.background.fill.fore_color.rgb = COLOR_BG_CONTENT

    title_box = slide.shapes.add_textbox(MARGIN_LEFT, Inches(0.55), CONTENT_WIDTH, Inches(0.65))
    tf = title_box.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_top = tf.margin_right = tf.margin_bottom = 0
    p = tf.paragraphs[0]
    set_p_text(p, title_text, font_size=Pt(26), bold=True, color=COLOR_PRIMARY_TEXT)

    line = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE,
        MARGIN_LEFT, Inches(1.25), CONTENT_WIDTH, Inches(0.02)
    )
    line.fill.solid()
    line.fill.fore_color.rgb = COLOR_LINE
    line.line.fill.background()

    add_speaker_note(slide, speaker_note)
    return slide


def add_tip_box(slide, lines_segments, top=Inches(5.9), height=Inches(1.0), label="Mẹo nhớ", bg_color=COLOR_TIP_BG):
    """Thêm hộp mẹo/lưu ý duy nhất trên slide: nền nhạt (#F4EFE6 hoặc #EAF2F4), không viền."""
    box = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE,
        MARGIN_LEFT, top, CONTENT_WIDTH, height
    )
    box.fill.solid()
    box.fill.fore_color.rgb = bg_color
    box.line.fill.background()

    tf = box.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    tf.margin_left = Inches(0.25)
    tf.margin_right = Inches(0.25)
    tf.margin_top = Inches(0.1)
    tf.margin_bottom = Inches(0.1)

    if isinstance(lines_segments, str):
        p = tf.paragraphs[0]
        p.line_spacing = 1.25
        if label:
            add_styled_run(p, f"★ {label}: ", Pt(18), color=COLOR_ACCENT_2, bold=True, is_korean=False)
        add_styled_run(p, lines_segments, Pt(18), color=COLOR_PRIMARY_TEXT)
    else:
        for idx, seg_list in enumerate(lines_segments):
            p = tf.paragraphs[0] if idx == 0 else tf.add_paragraph()
            p.line_spacing = 1.25
            if idx == 0 and label:
                add_styled_run(p, f"★ {label}: ", Pt(18), color=COLOR_ACCENT_2, bold=True, is_korean=False)
            for txt, col, bld, is_kr in seg_list:
                add_styled_run(p, txt, Pt(18), color=col, bold=bld, is_korean=is_kr)


# ==========================================
# CÁC HÀM XÂY DỰNG TỪNG SLIDE (1 -> 10)
# ==========================================

def build_slide_01(prs):
    """Slide 1: Trang bìa Buổi 12"""
    topics = [
        "Hệ thống Từ vựng theo nhóm, Từ trái nghĩa & Đối ứng giới tính",
        "Phân biệt toàn bộ Trợ từ (은/는, 이/가, 을/를, 와/과, 에, 에서)",
        "Tổng hợp các Đuôi câu lịch sự, Kính ngữ, Mời & Rủ rê",
        "Luyện kỹ năng Mô tả tranh & Đọc hiểu chuẩn bị thi cuối khóa"
    ]
    note = "Nhắc học viên buổi này tổng hợp toàn bộ kiến thức sẽ xuất hiện trong đề thi cuối khóa (Buổi 16)."
    create_cover_slide(
        prs,
        "CHƯƠNG 5: ÔN TẬP TỔNG HỢP (CHƯƠNG 1 – CHƯƠNG 4)",
        "Buổi 12 – Hệ thống kiến thức chuẩn bị thi cuối khóa",
        topics,
        note
    )


def build_slide_02(prs):
    """Slide 2: Ôn tập Từ vựng 1 – Phân loại theo chủ đề (Trang 106–107)"""
    slide = create_content_slide_base(prs, "1. Hệ thống Từ vựng theo nhóm")

    objects = [
        ("책", "sách"), ("의자", "ghế"), ("시계", "đồng hồ"), ("책상", "bàn học"),
        ("가방", "túi xách"), ("사전", "từ điển"), ("필통", "hộp bút"),
        ("연필", "bút chì"), ("신문", "báo"), ("탁자", "bàn trà")
    ]
    jobs = [
        ("의사", "bác sĩ"), ("군인", "quân nhân"), ("선생님", "giáo viên"),
        ("회사원", "nhân viên VP"), ("경찰관", "cảnh sát"), ("소방관", "lính cứu hỏa"),
        ("변호사", "luật sư"), ("외교관", "nhà ngoại giao"), ("요리사", "đầu bếp")
    ]
    places = [
        ("학교", "trường học"), ("도서관", "thư viện"), ("교실/강의실", "phòng học"),
        ("체육관", "phòng gym"), ("운동장", "sân vận động"), ("기숙사", "ký túc xá"),
        ("식당", "nhà hàng"), ("수영장", "hồ bơi"), ("화장실", "nhà vệ sinh")
    ]
    asia = [
        ("한국", "Hàn Quốc"), ("베트남", "Việt Nam"), ("중국", "Trung Quốc"),
        ("일본", "Nhật Bản"), ("몽골", "Mông Cổ")
    ]

    # Cột trái: Đồ vật & Châu Á
    l_box = slide.shapes.add_textbox(MARGIN_LEFT, Inches(1.42), Inches(5.55), Inches(5.45))
    tf_l = l_box.text_frame
    tf_l.word_wrap = True
    tf_l.margin_left = tf_l.margin_top = 0

    p_oh = tf_l.paragraphs[0]
    p_oh.space_after = Pt(4)
    add_styled_run(p_oh, "•  Đồ vật (", Pt(20), color=COLOR_ACCENT_1, bold=True)
    add_styled_run(p_oh, "사물", Pt(20), color=COLOR_ACCENT_1, bold=True, is_korean=True)
    add_styled_run(p_oh, "):", Pt(20), color=COLOR_ACCENT_1, bold=True)

    p_o = tf_l.add_paragraph()
    p_o.line_spacing = 1.35
    p_o.space_after = Pt(22)
    for i, (kr, vi) in enumerate(objects):
        add_styled_run(p_o, f"{kr} ", Pt(19), color=COLOR_ACCENT_1, bold=True, is_korean=True)
        add_styled_run(p_o, f"({vi})", Pt(18), color=COLOR_PRIMARY_TEXT)
        if i < len(objects) - 1:
            add_styled_run(p_o, ",  ", Pt(18), color=COLOR_PRIMARY_TEXT)

    p_ah = tf_l.add_paragraph()
    p_ah.space_after = Pt(4)
    add_styled_run(p_ah, "•  Châu Á (", Pt(20), color=COLOR_ACCENT_2, bold=True)
    add_styled_run(p_ah, "아시아", Pt(20), color=COLOR_ACCENT_2, bold=True, is_korean=True)
    add_styled_run(p_ah, "):", Pt(20), color=COLOR_ACCENT_2, bold=True)

    p_a = tf_l.add_paragraph()
    p_a.line_spacing = 1.35
    p_a.space_after = Pt(8)
    for i, (kr, vi) in enumerate(asia):
        add_styled_run(p_a, f"{kr} ", Pt(19), color=COLOR_ACCENT_1, bold=True, is_korean=True)
        add_styled_run(p_a, f"({vi})", Pt(18), color=COLOR_PRIMARY_TEXT)
        if i < len(asia) - 1:
            add_styled_run(p_a, ",  ", Pt(18), color=COLOR_PRIMARY_TEXT)

    p_anote = tf_l.add_paragraph()
    p_anote.line_spacing = 1.3
    add_styled_run(p_anote, "(Lưu ý: ", Pt(18), color=COLOR_ACCENT_2, italic=True)
    add_styled_run(p_anote, "미국", Pt(18), color=COLOR_ACCENT_2, bold=True, is_korean=True)
    add_styled_run(p_anote, " Mỹ thuộc Bắc Mỹ, ", Pt(18), color=COLOR_ACCENT_2, italic=True)
    add_styled_run(p_anote, "독일", Pt(18), color=COLOR_ACCENT_2, bold=True, is_korean=True)
    add_styled_run(p_anote, " Đức thuộc Châu Âu)", Pt(18), color=COLOR_ACCENT_2, italic=True)

    # Đường kẻ dọc mảnh
    v_line = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE,
        MARGIN_LEFT + Inches(5.75), Inches(1.45), Inches(0.015), Inches(5.25)
    )
    v_line.fill.solid()
    v_line.fill.fore_color.rgb = COLOR_LINE
    v_line.line.fill.background()

    # Cột phải: Nghề nghiệp & Địa điểm
    r_box = slide.shapes.add_textbox(MARGIN_LEFT + Inches(6.0), Inches(1.42), Inches(5.73), Inches(5.45))
    tf_r = r_box.text_frame
    tf_r.word_wrap = True
    tf_r.margin_left = tf_r.margin_top = 0

    p_jh = tf_r.paragraphs[0]
    p_jh.space_after = Pt(4)
    add_styled_run(p_jh, "•  Nghề nghiệp (", Pt(20), color=COLOR_ACCENT_1, bold=True)
    add_styled_run(p_jh, "직업", Pt(20), color=COLOR_ACCENT_1, bold=True, is_korean=True)
    add_styled_run(p_jh, "):", Pt(20), color=COLOR_ACCENT_1, bold=True)

    p_j = tf_r.add_paragraph()
    p_j.line_spacing = 1.35
    p_j.space_after = Pt(22)
    for i, (kr, vi) in enumerate(jobs):
        add_styled_run(p_j, f"{kr} ", Pt(19), color=COLOR_ACCENT_1, bold=True, is_korean=True)
        add_styled_run(p_j, f"({vi})", Pt(18), color=COLOR_PRIMARY_TEXT)
        if i < len(jobs) - 1:
            add_styled_run(p_j, ",  ", Pt(18), color=COLOR_PRIMARY_TEXT)

    p_ph = tf_r.add_paragraph()
    p_ph.space_after = Pt(4)
    add_styled_run(p_ph, "•  Địa điểm (", Pt(20), color=COLOR_ACCENT_2, bold=True)
    add_styled_run(p_ph, "장소", Pt(20), color=COLOR_ACCENT_2, bold=True, is_korean=True)
    add_styled_run(p_ph, "):", Pt(20), color=COLOR_ACCENT_2, bold=True)

    p_p = tf_r.add_paragraph()
    p_p.line_spacing = 1.35
    for i, (kr, vi) in enumerate(places):
        add_styled_run(p_p, f"{kr} ", Pt(19), color=COLOR_ACCENT_1, bold=True, is_korean=True)
        add_styled_run(p_p, f"({vi})", Pt(18), color=COLOR_PRIMARY_TEXT)
        if i < len(places) - 1:
            add_styled_run(p_p, ",  ", Pt(18), color=COLOR_PRIMARY_TEXT)


def build_slide_03(prs):
    """Slide 3: Ôn tập Từ vựng 2 – Trái nghĩa & Đối ứng giới tính (Trang 107)"""
    slide = create_content_slide_base(prs, "2. Cặp từ Trái nghĩa & Đối ứng Nam – Nữ")

    col1 = [
        ("많다", "Nhiều", "적다", "Ít"),
        ("있다", "Có", "없다", "Không có"),
        ("크다", "To, lớn", "작다", "Nhỏ"),
        ("서다", "Đứng", "앉다", "Ngồi"),
        ("가르치다", "Dạy", "배우다", "Học"),
        ("가다", "Đi", "오다", "Đến")
    ]
    col2 = [
        ("누나", "Chị của nam", "형", "Anh của nam"),
        ("여자", "Nữ", "남자", "Nam"),
        ("어머니", "Mẹ", "아버지", "Cha"),
        ("할머니", "Bà", "할아버지", "Ông"),
        ("학생", "Học sinh", "선생님", "Giáo viên")
    ]

    def render_pair_col(left_x, title_txt, title_col, pairs):
        h_box = slide.shapes.add_textbox(left_x, Inches(1.45), Inches(5.6), Inches(0.45))
        tf_h = h_box.text_frame
        tf_h.word_wrap = True
        tf_h.margin_left = tf_h.margin_top = 0
        set_p_text(tf_h.paragraphs[0], title_txt, font_size=Pt(20), bold=True, color=title_col)

        b_box = slide.shapes.add_textbox(left_x, Inches(2.0), Inches(5.65), Inches(4.8))
        tf_b = b_box.text_frame
        tf_b.word_wrap = True
        tf_b.margin_left = tf_b.margin_top = 0

        for i, (k1, v1, k2, v2) in enumerate(pairs):
            p = tf_b.paragraphs[0] if i == 0 else tf_b.add_paragraph()
            p.line_spacing = 1.3
            p.space_after = Pt(16)
            add_styled_run(p, f"•  {k1} ", Pt(21), color=COLOR_ACCENT_1, bold=True, is_korean=True)
            add_styled_run(p, f"({v1}) ", Pt(18), color=COLOR_PRIMARY_TEXT)
            add_styled_run(p, "↔ ", Pt(19), color=COLOR_COVER_ACCENT, bold=True)
            add_styled_run(p, f"{k2} ", Pt(21), color=COLOR_ACCENT_2, bold=True, is_korean=True)
            add_styled_run(p, f"({v2})", Pt(18), color=COLOR_PRIMARY_TEXT)

    render_pair_col(MARGIN_LEFT, "Cột 1 – Từ trái nghĩa (Bài 4, Trang 107)", COLOR_ACCENT_1, col1)

    v_line = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE,
        MARGIN_LEFT + Inches(5.78), Inches(1.5), Inches(0.015), Inches(5.1)
    )
    v_line.fill.solid()
    v_line.fill.fore_color.rgb = COLOR_LINE
    v_line.line.fill.background()

    render_pair_col(MARGIN_LEFT + Inches(6.0), "Cột 2 – Đối ứng Nữ / Nam (Bài 5, Trang 107)", COLOR_ACCENT_2, col2)


def build_slide_04(prs):
    """Slide 4: Ôn tập Ngữ pháp 1 – Phân biệt 6 Trợ từ cốt lõi (Trang 108, 111)"""
    slide = create_content_slide_base(
        prs,
        "3. Bảng phân biệt Trợ từ (Rất hay ra thi)",
        "Nhấn mạnh câu bẫy trong Bài 20 (Trang 111): 수영장에 있습니다 (có mặt ở hồ bơi) vs 수영장에서 수영을 합니다 (bơi tại hồ bơi)."
    )

    table_shape = slide.shapes.add_table(7, 4, MARGIN_LEFT, Inches(1.42), CONTENT_WIDTH, Inches(5.4))
    table = table_shape.table
    table.columns[0].width = Inches(1.65)
    table.columns[1].width = Inches(3.25)
    table.columns[2].width = Inches(3.433)
    table.columns[3].width = Inches(3.4)

    headers = ["Trợ từ", "Chức năng", "Quy tắc gắn", "Ví dụ"]
    for c_idx, h_text in enumerate(headers):
        cell = table.cell(0, c_idx)
        cell.fill.solid()
        cell.fill.fore_color.rgb = COLOR_TABLE_HEADER_BG
        set_cell_border(cell, top=(COLOR_TABLE_BORDER, 12700), bottom=(COLOR_TABLE_BORDER, 12700))
        tf = cell.text_frame
        tf.word_wrap = True
        tf.vertical_anchor = MSO_ANCHOR.MIDDLE
        p = tf.paragraphs[0]
        p.alignment = PP_ALIGN.CENTER
        set_p_text(p, h_text, font_size=Pt(19), bold=True, color=COLOR_PRIMARY_TEXT)

    rows_data = [
        ("은 / 는", [("Chủ đề câu (", False), ("thì, là", False), (")", False)],
         [("Có batchim: ", False), ("은", True), (" / Không: ", False), ("는", True)], "저는 학생입니다."),
        ("이 / 가", [("Chủ ngữ (", False), ("ai / cái gì", False), (")", False)],
         [("Có batchim: ", False), ("이", True), (" / Không: ", False), ("가", True)], "교실이 좁습니다."),
        ("을 / 를", [("Tân ngữ (", False), ("tác động lên...", False), (")", False)],
         [("Có batchim: ", False), ("을", True), (" / Không: ", False), ("를", True)], "밥을 먹습니다."),
        ("와 / 과", [("Nối danh từ (", False), ("và, với", False), (")", False)],
         [("Không batchim: ", False), ("와", True), (" / Có: ", False), ("과", True)], "누나와 동생"),
        ("에", [("Ở tại (đứng yên) / Hướng đến", False)],
         [("Gắn sau địa điểm (", False), ("있다/가다", True), (")", False)], "수영장에 있습니다."),
        ("에서", [("Ở tại (có hành động diễn ra)", False)],
         [("Gắn sau địa điểm + Động từ", False)], "수영장에서 수영을 합니다.")
    ]

    for r_idx, (p_kr, func_parts, rule_parts, ex_kr) in enumerate(rows_data, start=1):
        for c_idx in range(4):
            cell = table.cell(r_idx, c_idx)
            cell.fill.solid()
            cell.fill.fore_color.rgb = COLOR_BG_CONTENT
            set_cell_border(cell, bottom=(COLOR_TABLE_BORDER, 12700))
            tf = cell.text_frame
            tf.word_wrap = True
            tf.vertical_anchor = MSO_ANCHOR.MIDDLE
            p = tf.paragraphs[0]
            p.alignment = PP_ALIGN.CENTER if c_idx == 0 else PP_ALIGN.LEFT

            if c_idx == 0:
                add_styled_run(p, p_kr, Pt(20), color=COLOR_ACCENT_2 if r_idx >= 5 else COLOR_ACCENT_1, bold=True, is_korean=True)
            elif c_idx == 1:
                for txt, is_kr in func_parts:
                    add_styled_run(p, txt, Pt(18), color=COLOR_PRIMARY_TEXT, is_korean=is_kr)
            elif c_idx == 2:
                for txt, is_kr in rule_parts:
                    add_styled_run(p, txt, Pt(18), color=COLOR_ACCENT_1 if is_kr else COLOR_PRIMARY_TEXT, bold=is_kr, is_korean=is_kr)
            else:
                add_styled_run(p, ex_kr, Pt(18), color=COLOR_ACCENT_1, bold=True, is_korean=True)


def build_slide_05(prs):
    """Slide 5: Ôn tập Ngữ pháp 2 – Tổng hợp các Đuôi câu (Trang 108–109)"""
    slide = create_content_slide_base(prs, "4. Bảng chia Động từ / Tính từ theo mục đích nói")

    table_shape = slide.shapes.add_table(6, 4, MARGIN_LEFT, Inches(1.42), CONTENT_WIDTH, Inches(4.2))
    table = table_shape.table
    table.columns[0].width = Inches(3.2)
    table.columns[1].width = Inches(2.4)
    table.columns[2].width = Inches(2.4)
    table.columns[3].width = Inches(3.733)

    headers = ["Mục đích nói", "Không batchim", "Có batchim", "Ví dụ (가다 / 읽다)"]
    for c_idx, h_text in enumerate(headers):
        cell = table.cell(0, c_idx)
        cell.fill.solid()
        cell.fill.fore_color.rgb = COLOR_TABLE_HEADER_BG
        set_cell_border(cell, top=(COLOR_TABLE_BORDER, 12700), bottom=(COLOR_TABLE_BORDER, 12700))
        tf = cell.text_frame
        tf.word_wrap = True
        tf.vertical_anchor = MSO_ANCHOR.MIDDLE
        p = tf.paragraphs[0]
        p.alignment = PP_ALIGN.CENTER
        set_p_text(p, h_text, font_size=Pt(19), bold=True, color=COLOR_PRIMARY_TEXT)

    rows_data = [
        ("Câu kể lịch sự", "-ㅂ니다", "-습니다", ("갑니다", "읽습니다")),
        ("Câu hỏi lịch sự", "-ㅂ니까?", "-습니까?", ("갑니까?", "읽습니까?")),
        ("Tôn trọng người lớn", "-십니다", "-으십니다", ("가십니다", "읽으십니다")),
        ("Câu mời / Đề nghị", "-십시오", "-으십시오", ("가십시오", "읽으십시오")),
        ("Câu rủ rê (cùng...)", "-ㅂ시다", "-읍시다", ("갑시다", "읽읍시다"))
    ]

    for r_idx, (purpose, no_b, has_b, (ex1, ex2)) in enumerate(rows_data, start=1):
        for c_idx in range(4):
            cell = table.cell(r_idx, c_idx)
            cell.fill.solid()
            cell.fill.fore_color.rgb = COLOR_BG_CONTENT
            set_cell_border(cell, bottom=(COLOR_TABLE_BORDER, 12700))
            tf = cell.text_frame
            tf.word_wrap = True
            tf.vertical_anchor = MSO_ANCHOR.MIDDLE
            p = tf.paragraphs[0]
            p.alignment = PP_ALIGN.LEFT if c_idx == 0 else PP_ALIGN.CENTER

            if c_idx == 0:
                add_styled_run(p, purpose, Pt(18), color=COLOR_PRIMARY_TEXT, bold=True)
            elif c_idx == 1:
                add_styled_run(p, no_b, Pt(19), color=COLOR_ACCENT_1, bold=True, is_korean=True)
            elif c_idx == 2:
                add_styled_run(p, has_b, Pt(19), color=COLOR_ACCENT_2, bold=True, is_korean=True)
            else:
                add_styled_run(p, ex1, Pt(19), color=COLOR_ACCENT_1, bold=True, is_korean=True)
                add_styled_run(p, "  /  ", Pt(18), color=COLOR_PRIMARY_TEXT)
                add_styled_run(p, ex2, Pt(19), color=COLOR_ACCENT_1, bold=True, is_korean=True)

    tip_lines = [[
        ("있다", COLOR_ACCENT_1, True, True),
        (" → ", COLOR_COVER_ACCENT, True, False),
        ("계십니다", COLOR_ACCENT_2, True, True),
        (" (kính ngữ);     ", COLOR_PRIMARY_TEXT, False, False),
        ("살다", COLOR_ACCENT_1, True, True),
        (" → ", COLOR_COVER_ACCENT, True, False),
        ("삽시다", COLOR_ACCENT_2, True, True),
        (" (bỏ ㄹ).", COLOR_PRIMARY_TEXT, False, False)
    ]]
    add_tip_box(slide, tip_lines, top=Inches(5.9), height=Inches(0.95), label="2 Trường hợp đặc biệt")


def build_slide_06(prs):
    """Slide 6: Luyện tập tổng hợp 1 – Sắp xếp câu & Điền trợ từ (Trang 107–108)"""
    slide = create_content_slide_base(prs, "Thực hành 1: Sắp xếp câu chuẩn trật tự tiếng Hàn")

    box = slide.shapes.add_textbox(MARGIN_LEFT, Inches(1.5), CONTENT_WIDTH, Inches(4.0))
    tf = box.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0

    # Câu 1
    p1_q = tf.paragraphs[0]
    p1_q.line_spacing = 1.3
    p1_q.space_after = Pt(6)
    add_styled_run(p1_q, "1.  ", Pt(21), color=COLOR_PRIMARY_TEXT, bold=True)
    add_styled_run(p1_q, "위에,  책상,  연필이,  있습니다", Pt(22), color=COLOR_PRIMARY_TEXT, is_korean=True)

    p1_a = tf.add_paragraph()
    p1_a.line_spacing = 1.3
    p1_a.space_after = Pt(24)
    add_styled_run(p1_a, "     →  ", Pt(22), color=COLOR_COVER_ACCENT, bold=True)
    add_styled_run(p1_a, "연필이 책상 위에 있습니다.  ", Pt(24), color=COLOR_ACCENT_1, bold=True, is_korean=True)
    add_styled_run(p1_a, "(Bút chì ở trên bàn.)", Pt(19), color=COLOR_PRIMARY_TEXT, italic=True)

    # Câu 2
    p2_q = tf.add_paragraph()
    p2_q.line_spacing = 1.3
    p2_q.space_after = Pt(6)
    add_styled_run(p2_q, "2.  ", Pt(21), color=COLOR_PRIMARY_TEXT, bold=True)
    add_styled_run(p2_q, "메이 씨와,  마이클 씨가,  공부합니다,  도서관에서", Pt(22), color=COLOR_PRIMARY_TEXT, is_korean=True)

    p2_a = tf.add_paragraph()
    p2_a.line_spacing = 1.3
    add_styled_run(p2_a, "     →  ", Pt(22), color=COLOR_COVER_ACCENT, bold=True)
    add_styled_run(p2_a, "메이 씨와 마이클 씨가 도서관에서 공부합니다.\n", Pt(24), color=COLOR_ACCENT_1, bold=True, is_korean=True)
    add_styled_run(p2_a, "          (Mei và Michael học bài ở thư viện.)", Pt(19), color=COLOR_PRIMARY_TEXT, italic=True)

    tip_lines = [[
        ("누구 + 가", COLOR_ACCENT_1, True, True),
        ("  →  ", COLOR_COVER_ACCENT, True, False),
        ("누가", COLOR_ACCENT_2, True, True),
        ("   (", COLOR_PRIMARY_TEXT, False, False),
        ("누가 책을 읽습니까?", COLOR_ACCENT_1, True, True),
        (" – Ai đọc sách?)", COLOR_PRIMARY_TEXT, False, False)
    ]]
    add_tip_box(slide, tip_lines, top=Inches(5.8), height=Inches(1.0), label="Phản xạ nhanh (Từ để hỏi)")


def build_slide_07(prs):
    """Slide 7: Luyện tập tổng hợp 2 – Mô tả tranh phòng học & phòng ngủ (Trang 109, 111)"""
    slide = create_content_slide_base(prs, "Thực hành 2: Hỏi – Đáp theo tranh")

    box = slide.shapes.add_textbox(MARGIN_LEFT, Inches(1.42), CONTENT_WIDTH, Inches(5.4))
    tf = box.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0

    # Tranh 1
    p_h1 = tf.paragraphs[0]
    p_h1.space_after = Pt(8)
    add_styled_run(p_h1, "•  Tranh 1 – Phòng học (Trang 109):", Pt(21), color=COLOR_ACCENT_1, bold=True)

    p1a = tf.add_paragraph()
    p1a.line_spacing = 1.3
    p1a.space_after = Pt(4)
    add_styled_run(p1a, "   Q: ", Pt(19), color=COLOR_ACCENT_2, bold=True)
    add_styled_run(p1a, "메이 씨 책상 위에 무엇이 있습니까? ", Pt(20), color=COLOR_PRIMARY_TEXT, is_korean=True)
    add_styled_run(p1a, "(Trên bàn Mei có gì?)", Pt(18), color=COLOR_PRIMARY_TEXT, italic=True)

    p1b = tf.add_paragraph()
    p1b.line_spacing = 1.3
    p1b.space_after = Pt(10)
    add_styled_run(p1b, "   A: ", Pt(19), color=COLOR_ACCENT_1, bold=True)
    add_styled_run(p1b, "책이 있습니다. ", Pt(21), color=COLOR_ACCENT_1, bold=True, is_korean=True)
    add_styled_run(p1b, "(Có quyển sách.)", Pt(18), color=COLOR_PRIMARY_TEXT, italic=True)

    p1c = tf.add_paragraph()
    p1c.line_spacing = 1.3
    p1c.space_after = Pt(4)
    add_styled_run(p1c, "   Q: ", Pt(19), color=COLOR_ACCENT_2, bold=True)
    add_styled_run(p1c, "누가 책을 읽습니까? ", Pt(20), color=COLOR_PRIMARY_TEXT, is_korean=True)
    add_styled_run(p1c, "(Ai đang đọc sách?)", Pt(18), color=COLOR_PRIMARY_TEXT, italic=True)

    p1d = tf.add_paragraph()
    p1d.line_spacing = 1.3
    p1d.space_after = Pt(20)
    add_styled_run(p1d, "   A: ", Pt(19), color=COLOR_ACCENT_1, bold=True)
    add_styled_run(p1d, "메이 씨와 니타야 씨, 마이클 씨가 책을 읽습니다.", Pt(21), color=COLOR_ACCENT_1, bold=True, is_korean=True)

    # Tranh 2
    p_h2 = tf.add_paragraph()
    p_h2.space_after = Pt(8)
    add_styled_run(p_h2, "•  Tranh 2 – Phòng ngủ (Trang 111):", Pt(21), color=COLOR_ACCENT_2, bold=True)

    p2a = tf.add_paragraph()
    p2a.line_spacing = 1.3
    p2a.space_after = Pt(8)
    add_styled_run(p2a, "   Q: ", Pt(19), color=COLOR_ACCENT_2, bold=True)
    add_styled_run(p2a, "가방이 어디에 있습니까? ", Pt(20), color=COLOR_PRIMARY_TEXT, is_korean=True)
    add_styled_run(p2a, "(Cái túi ở đâu?)  →  ", Pt(18), color=COLOR_PRIMARY_TEXT, italic=True)
    add_styled_run(p2a, "의자 위에 있습니다. ", Pt(21), color=COLOR_ACCENT_1, bold=True, is_korean=True)
    add_styled_run(p2a, "(Ở trên ghế.)", Pt(18), color=COLOR_PRIMARY_TEXT, italic=True)

    p2b = tf.add_paragraph()
    p2b.line_spacing = 1.3
    add_styled_run(p2b, "   Q: ", Pt(19), color=COLOR_ACCENT_2, bold=True)
    add_styled_run(p2b, "이 사람은 무엇을 합니까? ", Pt(20), color=COLOR_PRIMARY_TEXT, is_korean=True)
    add_styled_run(p2b, "(Người này làm gì?)  →  ", Pt(18), color=COLOR_PRIMARY_TEXT, italic=True)
    add_styled_run(p2b, "침대에서 책을 읽습니다.", Pt(21), color=COLOR_ACCENT_1, bold=True, is_korean=True)


def build_slide_08(prs):
    """Slide 8: Luyện tập tổng hợp 3 – Đọc hiểu sơ đồ trường học (Trang 113)"""
    slide = create_content_slide_base(prs, "Thực hành 3: Đọc đoạn văn xác định vị trí")

    # 1 khối nền màu nhạt (không viền) cho đoạn văn đọc hiểu
    read_box = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE,
        MARGIN_LEFT, Inches(1.45), CONTENT_WIDTH, Inches(2.5)
    )
    read_box.fill.solid()
    read_box.fill.fore_color.rgb = COLOR_MINT_BG
    read_box.line.fill.background()

    tf_r = read_box.text_frame
    tf_r.word_wrap = True
    tf_r.vertical_anchor = MSO_ANCHOR.MIDDLE
    tf_r.margin_left = Inches(0.3)
    tf_r.margin_right = Inches(0.3)

    p_hd = tf_r.paragraphs[0]
    p_hd.space_after = Pt(8)
    add_styled_run(p_hd, "Đoạn văn mẫu (Bài 25, Trang 113):", Pt(18), color=COLOR_ACCENT_2, bold=True)

    p_txt = tf_r.add_paragraph()
    p_txt.line_spacing = 1.4
    passage = (
        "제 이름은 왕핑입니다. 저는 한국대학교 기숙사에 있습니다. 기숙사는 방이 작습니다. "
        "기숙사 앞에 식당이 있습니다. 도서관이 큽니다. 도서관 옆에 운동장이 있습니다. "
        "운동장 뒤에 체육관이 있습니다."
    )
    add_styled_run(p_txt, passage, Pt(21), color=COLOR_PRIMARY_TEXT, bold=True, is_korean=True)

    # Hướng dẫn giải nhanh đặt trực tiếp trên nền slide
    ans_box = slide.shapes.add_textbox(MARGIN_LEFT, Inches(4.2), CONTENT_WIDTH, Inches(2.5))
    tf_a = ans_box.text_frame
    tf_a.word_wrap = True
    tf_a.margin_left = tf_a.margin_top = 0

    p_ah = tf_a.paragraphs[0]
    p_ah.space_after = Pt(10)
    add_styled_run(p_ah, "Hướng dẫn giải nhanh:", Pt(21), color=COLOR_ACCENT_1, bold=True)

    hints = [
        [("도서관", True, COLOR_ACCENT_1), (" (Thư viện)  →  bên cạnh (", False, COLOR_PRIMARY_TEXT),
         ("옆", True, COLOR_ACCENT_2), (") là ", False, COLOR_PRIMARY_TEXT),
         ("운동장 (Sân vận động)", True, COLOR_ACCENT_1), (".", False, COLOR_PRIMARY_TEXT)],
        [("Phía sau (", False, COLOR_PRIMARY_TEXT), ("뒤", True, COLOR_ACCENT_2),
         (") sân vận động là ", False, COLOR_PRIMARY_TEXT),
         ("체육관 (Phòng tập thể dục)", True, COLOR_ACCENT_1), (".", False, COLOR_PRIMARY_TEXT)],
        [("Trước (", False, COLOR_PRIMARY_TEXT), ("앞", True, COLOR_ACCENT_2),
         (") ký túc xá (", False, COLOR_PRIMARY_TEXT), ("기숙사", True, COLOR_ACCENT_1),
         (") là ", False, COLOR_PRIMARY_TEXT), ("식당 (Nhà ăn)", True, COLOR_ACCENT_1), (".", False, COLOR_PRIMARY_TEXT)]
    ]

    for segs in hints:
        p_h = tf_a.add_paragraph()
        p_h.line_spacing = 1.35
        p_h.space_after = Pt(8)
        add_styled_run(p_h, "•  ", Pt(20), color=COLOR_ACCENT_1, bold=True)
        for txt, bld, col in segs:
            add_styled_run(p_h, txt, Pt(20), color=col, bold=bld)


def build_slide_09(prs):
    """Slide 9: Tổng hợp 4 Quy tắc Phát âm (Chương 1 – Chương 4)"""
    slide = create_content_slide_base(prs, "5. Tổng kết 4 mẹo phát âm chuẩn")

    box = slide.shapes.add_textbox(MARGIN_LEFT, Inches(1.5), CONTENT_WIDTH, Inches(5.3))
    tf = box.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0

    # Mẹo 1
    p1 = tf.paragraphs[0]
    p1.line_spacing = 1.35
    p1.space_after = Pt(20)
    add_styled_run(p1, "1.  ㅂ gặp ㄴ đọc thành [ㅁ]:  ", Pt(22), color=COLOR_ACCENT_1, bold=True)
    add_styled_run(p1, "입니다", Pt(22), color=COLOR_ACCENT_1, bold=True, is_korean=True)
    add_styled_run(p1, " → ", Pt(20), color=COLOR_COVER_ACCENT, bold=True)
    add_styled_run(p1, "[임니다]", Pt(22), color=COLOR_ACCENT_2, bold=True, is_korean=True)
    add_styled_run(p1, ",   ", Pt(20), color=COLOR_PRIMARY_TEXT)
    add_styled_run(p1, "갑니까", Pt(22), color=COLOR_ACCENT_1, bold=True, is_korean=True)
    add_styled_run(p1, " → ", Pt(20), color=COLOR_COVER_ACCENT, bold=True)
    add_styled_run(p1, "[감니까]", Pt(22), color=COLOR_ACCENT_2, bold=True, is_korean=True)

    # Mẹo 2
    p2 = tf.add_paragraph()
    p2.line_spacing = 1.35
    p2.space_after = Pt(20)
    add_styled_run(p2, "2.  Nối âm sang ㅇ:  ", Pt(22), color=COLOR_ACCENT_1, bold=True)
    add_styled_run(p2, "이름은", Pt(22), color=COLOR_ACCENT_1, bold=True, is_korean=True)
    add_styled_run(p2, " → ", Pt(20), color=COLOR_COVER_ACCENT, bold=True)
    add_styled_run(p2, "[이르믄]", Pt(22), color=COLOR_ACCENT_2, bold=True, is_korean=True)
    add_styled_run(p2, ",   ", Pt(20), color=COLOR_PRIMARY_TEXT)
    add_styled_run(p2, "책이", Pt(22), color=COLOR_ACCENT_1, bold=True, is_korean=True)
    add_styled_run(p2, " → ", Pt(20), color=COLOR_COVER_ACCENT, bold=True)
    add_styled_run(p2, "[채기]", Pt(22), color=COLOR_ACCENT_2, bold=True, is_korean=True)

    # Mẹo 3
    p3 = tf.add_paragraph()
    p3.line_spacing = 1.35
    p3.space_after = Pt(20)
    add_styled_run(p3, "3.  Đọc căng ㄱ thành [ㄲ]:  ", Pt(22), color=COLOR_ACCENT_1, bold=True)
    add_styled_run(p3, "학교", Pt(22), color=COLOR_ACCENT_1, bold=True, is_korean=True)
    add_styled_run(p3, " → ", Pt(20), color=COLOR_COVER_ACCENT, bold=True)
    add_styled_run(p3, "[학꾜]", Pt(22), color=COLOR_ACCENT_2, bold=True, is_korean=True)
    add_styled_run(p3, ",   ", Pt(20), color=COLOR_PRIMARY_TEXT)
    add_styled_run(p3, "체육관", Pt(22), color=COLOR_ACCENT_1, bold=True, is_korean=True)
    add_styled_run(p3, " → ", Pt(20), color=COLOR_COVER_ACCENT, bold=True)
    add_styled_run(p3, "[체육꽌]", Pt(22), color=COLOR_ACCENT_2, bold=True, is_korean=True)

    # Mẹo 4
    p4 = tf.add_paragraph()
    p4.line_spacing = 1.35
    add_styled_run(p4, "4.  Ngữ điệu câu hỏi:  ", Pt(22), color=COLOR_ACCENT_1, bold=True)
    add_styled_run(p4, "Hỏi Có/Không → ", Pt(20), color=COLOR_PRIMARY_TEXT)
    add_styled_run(p4, "lên giọng", Pt(20), color=COLOR_ACCENT_2, bold=True)
    add_styled_run(p4, " (", Pt(20), color=COLOR_PRIMARY_TEXT)
    add_styled_run(p4, "있습니까?", Pt(21), color=COLOR_ACCENT_1, bold=True, is_korean=True)
    add_styled_run(p4, " ↗);  Hỏi có từ để hỏi / Câu kể → ", Pt(20), color=COLOR_PRIMARY_TEXT)
    add_styled_run(p4, "xuống giọng", Pt(20), color=COLOR_ACCENT_1, bold=True)
    add_styled_run(p4, " (", Pt(20), color=COLOR_PRIMARY_TEXT)
    add_styled_run(p4, "무엇입니까?", Pt(21), color=COLOR_ACCENT_1, bold=True, is_korean=True)
    add_styled_run(p4, " ↘).", Pt(20), color=COLOR_PRIMARY_TEXT)


def build_slide_10(prs):
    """Slide 10: Kế hoạch ôn tập Buổi 13 – 15 & Thi cuối khóa (Buổi 16)"""
    slide = create_content_slide_base(prs, "Chuẩn bị cho giai đoạn luyện giao tiếp & Thi cuối khóa")

    box = slide.shapes.add_textbox(MARGIN_LEFT, Inches(1.55), CONTENT_WIDTH, Inches(4.0))
    tf = box.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0

    p_hd = tf.paragraphs[0]
    p_hd.space_after = Pt(14)
    add_styled_run(p_hd, "Lộ trình 4 buổi cuối:", Pt(22), color=COLOR_ACCENT_1, bold=True)

    p1 = tf.add_paragraph()
    p1.line_spacing = 1.35
    p1.space_after = Pt(14)
    add_styled_run(p1, "•  Buổi 13 – 14: ", Pt(21), color=COLOR_ACCENT_1, bold=True)
    add_styled_run(p1, "Luyện phản xạ giao tiếp theo tình huống thực tế (Chào hỏi, Giới thiệu bản thân & gia đình, Hỏi đường/vị trí) + Mở rộng từ vựng giao tiếp.", Pt(20), color=COLOR_PRIMARY_TEXT)

    p2 = tf.add_paragraph()
    p2.line_spacing = 1.35
    p2.space_after = Pt(14)
    add_styled_run(p2, "•  Buổi 15: ", Pt(21), color=COLOR_ACCENT_1, bold=True)
    add_styled_run(p2, "Làm đề thi thử tổng hợp & Chữa lỗi sai thường gặp.", Pt(20), color=COLOR_PRIMARY_TEXT)

    p3 = tf.add_paragraph()
    p3.line_spacing = 1.35
    add_styled_run(p3, "•  Buổi 16: ", Pt(21), color=COLOR_ACCENT_2, bold=True)
    add_styled_run(p3, "THI KẾT THÚC KHÓA.", Pt(22), color=COLOR_ACCENT_2, bold=True)

    add_tip_box(
        slide,
        "Hoàn thành toàn bộ bài tập Chương 5 (Trang 106–113) và làm trọn bộ đề ôn tập tổng hợp trên Website.",
        top=Inches(5.8),
        height=Inches(1.0),
        label="Nhiệm vụ về nhà"
    )


def apply_global_font_rules(prs):
    """Đảm bảo 100% các run dùng Arial cho Latin/Việt và Malgun Gothic (a:ea) cho tiếng Hàn."""
    for slide in prs.slides:
        for shape in slide.shapes:
            if shape.has_text_frame:
                for p in shape.text_frame.paragraphs:
                    for r in p.runs:
                        set_run_fonts(r, is_korean=is_pure_korean(r.text))
            elif shape.has_table:
                for row in shape.table.rows:
                    for cell in row.cells:
                        for p in cell.text_frame.paragraphs:
                            for r in p.runs:
                                set_run_fonts(r, is_korean=is_pure_korean(r.text))


def main():
    prs = pptx.Presentation()
    prs.slide_width = SLIDE_WIDTH
    prs.slide_height = SLIDE_HEIGHT

    slide_builders = [
        build_slide_01, build_slide_02, build_slide_03, build_slide_04, build_slide_05,
        build_slide_06, build_slide_07, build_slide_08, build_slide_09, build_slide_10
    ]

    print(f"Bắt đầu khởi tạo {len(slide_builders)} slide Chương 5...")
    for idx, builder in enumerate(slide_builders, start=1):
        builder(prs)
        print(f" - Đã tạo Slide {idx}")

    apply_global_font_rules(prs)

    output_dir = "output_pptx"
    os.makedirs(output_dir, exist_ok=True)
    output_path = os.path.join(output_dir, "Bai_05_Chapter5.pptx")

    prs.save(output_path)
    print(f"\nXuất file thành công! Đường dẫn: {output_path}")
    print(f"Tổng số slide: {len(prs.slides)}")


if __name__ == "__main__":
    main()
