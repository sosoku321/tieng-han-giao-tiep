"""
Script tạo file PowerPoint Bai_02_Chapter2.pptx từ slides_md/slide_02_chapter2.md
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

    # Dải màu vàng đất ấm làm điểm nhấn
    accent_bar = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE,
        MARGIN_LEFT, Inches(1.3), Inches(0.9), Inches(0.08)
    )
    accent_bar.fill.solid()
    accent_bar.fill.fore_color.rgb = COLOR_COVER_ACCENT
    accent_bar.line.fill.background()

    # Nhãn giáo trình
    tag_box = slide.shapes.add_textbox(MARGIN_LEFT, Inches(1.5), CONTENT_WIDTH, Inches(0.45))
    tf_tag = tag_box.text_frame
    tf_tag.word_wrap = True
    p_tag = tf_tag.paragraphs[0]
    set_p_text(p_tag, "GIÁO TRÌNH TIẾNG HÀN THỰC HÀNH 1 (TRANG 70 – 81)", font_size=Pt(16), bold=True, color=COLOR_COVER_ACCENT)

    # Tiêu đề chính
    title_box = slide.shapes.add_textbox(MARGIN_LEFT, Inches(2.05), CONTENT_WIDTH, Inches(1.1))
    tf_title = title_box.text_frame
    tf_title.word_wrap = True
    p_title = tf_title.paragraphs[0]
    set_p_text(p_title, title_text, font_size=Pt(36), bold=True, color=COLOR_COVER_TEXT)

    # Tiêu đề phụ buổi học
    sub_box = slide.shapes.add_textbox(MARGIN_LEFT, Inches(3.2), CONTENT_WIDTH, Inches(0.65))
    tf_sub = sub_box.text_frame
    tf_sub.word_wrap = True
    p_sub = tf_sub.paragraphs[0]
    set_p_text(p_sub, subtitle_text.upper(), font_size=Pt(20), bold=True, color=COLOR_COVER_ACCENT)

    # Đường phân cách mảnh
    div_line = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE,
        MARGIN_LEFT, Inches(4.0), Inches(8.5), Inches(0.02)
    )
    div_line.fill.solid()
    div_line.fill.fore_color.rgb = COLOR_LINE
    div_line.line.fill.background()

    # Danh sách nội dung chính
    content_box = slide.shapes.add_textbox(MARGIN_LEFT, Inches(4.2), CONTENT_WIDTH, Inches(2.6))
    tf_content = content_box.text_frame
    tf_content.word_wrap = True

    p_head = tf_content.paragraphs[0]
    set_p_text(p_head, "Nội dung trọng tâm buổi học:", font_size=Pt(20), bold=True, color=COLOR_COVER_TEXT)
    p_head.space_after = Pt(12)

    for topic in topics:
        p_item = tf_content.add_paragraph()
        set_p_text(p_item, f"•  {topic}", font_size=Pt(20), bold=False, color=COLOR_COVER_TEXT)
        p_item.line_spacing = 1.3
        p_item.space_after = Pt(8)

    add_speaker_note(slide, speaker_note)
    return slide


def create_content_slide_base(prs, title_text, speaker_note=""):
    """Tạo slide nội dung chuẩn với Header 26pt và đường gạch ngang mảnh #D6CFC7."""
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    slide.background.fill.solid()
    slide.background.fill.fore_color.rgb = COLOR_BG_CONTENT

    # Tiêu đề Header
    title_box = slide.shapes.add_textbox(MARGIN_LEFT, Inches(0.55), CONTENT_WIDTH, Inches(0.65))
    tf = title_box.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_top = tf.margin_right = tf.margin_bottom = 0
    p = tf.paragraphs[0]
    set_p_text(p, title_text, font_size=Pt(26), bold=True, color=COLOR_PRIMARY_TEXT)

    # Đường kẻ ngang mảnh #D6CFC7 phía dưới tiêu đề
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
    """
    Thêm hộp mẹo/lưu ý duy nhất trên slide: nền nhạt (#F4EFE6 hoặc #EAF2F4), không viền.
    lines_segments: list các dòng, mỗi dòng là list tuple (text, color, bold, is_korean) hoặc chuỗi đơn.
    """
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
# CÁC HÀM XÂY DỰNG TỪNG SLIDE (1 -> 14)
# ==========================================

def build_slide_01(prs):
    """Slide 1: Trang bìa Buổi 6"""
    topics = [
        "Từ vựng: 5 Châu lục, 17 Quốc gia & Nghề nghiệp",
        "Hội thoại giới thiệu tên và quốc tịch",
        "Ngữ pháp 1: Trợ từ chủ đề 은/는"
    ]
    note = "Ôn nhanh 3 phút câu chào hỏi Chương 1 (안녕하십니까?, 만나서 반갑습니다) trước khi vào bài."
    create_cover_slide(
        prs,
        "CHƯƠNG 2: 저는 왕핑입니다 (TÔI LÀ WANG PING) – BUỔI 6",
        "Từ vựng Quốc gia – Nghề nghiệp, Đàm thoại & Trợ từ 은/는",
        topics,
        note
    )


def build_slide_02(prs):
    """Slide 2: Từ vựng 1 – 5 Châu lục & Các nước Châu Á (Trang 71)"""
    slide = create_content_slide_base(prs, "1. Tên các nước (나라) – Phần 1")

    # Phần 1: 5 Châu lục
    cont_box = slide.shapes.add_textbox(MARGIN_LEFT, Inches(1.42), CONTENT_WIDTH, Inches(1.35))
    tf_c = cont_box.text_frame
    tf_c.word_wrap = True
    tf_c.margin_left = tf_c.margin_top = 0

    p_ch = tf_c.paragraphs[0]
    p_ch.space_after = Pt(8)
    add_styled_run(p_ch, "•  5 Châu lục (Cần nhớ để làm bài phân loại):", Pt(21), color=COLOR_ACCENT_2, bold=True)

    continents = [
        ("아시아", "Châu Á"), ("유럽", "Châu Âu"), ("북아메리카", "Bắc Mỹ"),
        ("오세아니아", "Châu Đại Dương"), ("아프리카", "Châu Phi")
    ]
    p_c1 = tf_c.add_paragraph()
    p_c1.line_spacing = 1.3
    for i, (kr, vi) in enumerate(continents):
        if i == 3:
            p_c1 = tf_c.add_paragraph()
            p_c1.line_spacing = 1.3
        add_styled_run(p_c1, f"   {kr} ", Pt(22), color=COLOR_ACCENT_1, bold=True, is_korean=True)
        add_styled_run(p_c1, f"({vi})", Pt(19), color=COLOR_PRIMARY_TEXT)
        if i not in (2, 4):
            add_styled_run(p_c1, "   |   ", Pt(19), color=COLOR_LINE)

    # Đường kẻ phân cách ngang mảnh
    sep = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE,
        MARGIN_LEFT, Inches(2.95), CONTENT_WIDTH, Inches(0.015)
    )
    sep.fill.solid()
    sep.fill.fore_color.rgb = COLOR_LINE
    sep.line.fill.background()

    # Phần 2: Các nước Châu Á (8 nước chia 2 cột)
    asia_hd = slide.shapes.add_textbox(MARGIN_LEFT, Inches(3.1), CONTENT_WIDTH, Inches(0.45))
    tf_ah = asia_hd.text_frame
    tf_ah.word_wrap = True
    tf_ah.margin_left = tf_ah.margin_top = 0
    p_ah = tf_ah.paragraphs[0]
    add_styled_run(p_ah, "•  Các nước Châu Á (", Pt(21), color=COLOR_ACCENT_1, bold=True)
    add_styled_run(p_ah, "아시아", Pt(22), color=COLOR_ACCENT_1, bold=True, is_korean=True)
    add_styled_run(p_ah, "):", Pt(21), color=COLOR_ACCENT_1, bold=True)

    asia_col1 = [
        ("한국", "Hàn Quốc"),
        ("베트남", "Việt Nam"),
        ("중국", "Trung Quốc"),
        ("일본", "Nhật Bản")
    ]
    asia_col2 = [
        ("몽골", "Mông Cổ"),
        ("필리핀", "Philippines"),
        ("인도", "Ấn Độ"),
        ("인도네시아", "Indonesia")
    ]

    for c_idx, c_list in enumerate((asia_col1, asia_col2)):
        left_x = MARGIN_LEFT + c_idx * Inches(5.8)
        c_box = slide.shapes.add_textbox(left_x, Inches(3.65), Inches(5.5), Inches(3.1))
        tf_ac = c_box.text_frame
        tf_ac.word_wrap = True
        tf_ac.margin_left = tf_ac.margin_top = 0
        for i, (kr, vi) in enumerate(c_list):
            p = tf_ac.paragraphs[0] if i == 0 else tf_ac.add_paragraph()
            p.line_spacing = 1.3
            p.space_after = Pt(14)
            add_styled_run(p, f"   •  {kr}  ", Pt(26), color=COLOR_ACCENT_1, bold=True, is_korean=True)
            add_styled_run(p, f"({vi})", Pt(21), color=COLOR_PRIMARY_TEXT)


def build_slide_03(prs):
    """Slide 3: Từ vựng 1 – Các nước Châu Mỹ, Âu, Úc, Phi (Trang 71)"""
    slide = create_content_slide_base(prs, "1. Tên các nước (나라) – Phần 2")

    groups = [
        ("Bắc Mỹ", "북아메리카", [("미국", "Mỹ / Hoa Kỳ"), ("캐나다", "Canada")]),
        ("Châu Âu", "유럽", [("영국", "Anh"), ("프랑스", "Pháp"), ("독일", "Đức"), ("러시아", "Nga")]),
        ("Châu Đại Dương", "오세아니아", [("호주", "Úc"), ("뉴질랜드", "New Zealand")]),
        ("Châu Phi", "아프리카", [("이집트", "Ai Cập")])
    ]

    box = slide.shapes.add_textbox(MARGIN_LEFT, Inches(1.48), CONTENT_WIDTH, Inches(3.9))
    tf = box.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0

    for i, (cont_vi, cont_kr, countries) in enumerate(groups):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.line_spacing = 1.35
        p.space_after = Pt(16)

        add_styled_run(p, f"•  {cont_vi} (", Pt(20), color=COLOR_ACCENT_1, bold=True)
        add_styled_run(p, cont_kr, Pt(21), color=COLOR_ACCENT_1, bold=True, is_korean=True)
        add_styled_run(p, "):   ", Pt(20), color=COLOR_ACCENT_1, bold=True)

        for idx, (kr, vi) in enumerate(countries):
            add_styled_run(p, f"{kr} ", Pt(23), color=COLOR_ACCENT_1, bold=True, is_korean=True)
            add_styled_run(p, f"({vi})", Pt(19), color=COLOR_PRIMARY_TEXT)
            if idx < len(countries) - 1:
                add_styled_run(p, "  |  ", Pt(19), color=COLOR_LINE)

    tip_lines = [
        [
            ("Tên nước + ", COLOR_PRIMARY_TEXT, False, False),
            ("사람", COLOR_ACCENT_1, True, True),
            (" = ", COLOR_PRIMARY_TEXT, False, False),
            ("Người nước đó", COLOR_ACCENT_2, True, False),
            ("  (", COLOR_PRIMARY_TEXT, False, False),
            ("베트남 사람", COLOR_ACCENT_1, True, True),
            (" = Người Việt Nam)", COLOR_PRIMARY_TEXT, False, False)
        ],
        [
            ("     Tên nước + ", COLOR_PRIMARY_TEXT, False, False),
            ("어", COLOR_ACCENT_1, True, True),
            (" = ", COLOR_PRIMARY_TEXT, False, False),
            ("Tiếng nước đó", COLOR_ACCENT_2, True, False),
            ("  (", COLOR_PRIMARY_TEXT, False, False),
            ("한국어", COLOR_ACCENT_1, True, True),
            (" = Tiếng Hàn, ", COLOR_PRIMARY_TEXT, False, False),
            ("영어", COLOR_ACCENT_1, True, True),
            (" = Tiếng Anh)", COLOR_PRIMARY_TEXT, False, False)
        ]
    ]
    add_tip_box(slide, tip_lines, top=Inches(5.65), height=Inches(1.2), label="Công thức mở rộng")


def build_slide_04(prs):
    """Slide 4: Từ vựng 2 – Nghề nghiệp (직업) (Trang 71)"""
    slide = create_content_slide_base(prs, "2. Từ vựng Nghề nghiệp (직업)")

    col1 = [
        ("학생", "Học sinh, sinh viên", ""),
        ("선생님", "Giáo viên", ""),
        ("의사", "Bác sĩ", ""),
        ("회사원", "Nhân viên văn phòng", ""),
        ("주부", "Nội trợ", "")
    ]
    col2 = [
        ("경찰관", "Cảnh sát", ""),
        ("군인", "Quân nhân / Bộ đội", ""),
        ("소방관", "Lính cứu hỏa", ""),
        ("변호사", "Luật sư", ""),
        ("외교관", "Nhà ngoại giao", ""),
        ("요리사", "Đầu bếp", "từ mở rộng trong bài ôn tập")
    ]

    for c_idx, c_list in enumerate((col1, col2)):
        left_x = MARGIN_LEFT + c_idx * Inches(6.05)
        box = slide.shapes.add_textbox(left_x, Inches(1.55), Inches(5.68), Inches(5.2))
        tf = box.text_frame
        tf.word_wrap = True
        tf.margin_left = tf.margin_top = 0

        for i, (kr, vi, note) in enumerate(c_list):
            p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
            p.line_spacing = 1.3
            p.space_after = Pt(16)
            add_styled_run(p, f"•  {kr}  ", Pt(26), color=COLOR_ACCENT_1, bold=True, is_korean=True)
            add_styled_run(p, f"({vi}", Pt(20), color=COLOR_PRIMARY_TEXT)
            if note:
                add_styled_run(p, f" – {note}", Pt(18), color=COLOR_ACCENT_2, italic=True)
            add_styled_run(p, ")", Pt(20), color=COLOR_PRIMARY_TEXT)

    # Đường kẻ dọc mảnh chia 2 cột
    v_line = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE,
        MARGIN_LEFT + Inches(5.78), Inches(1.55), Inches(0.015), Inches(5.0)
    )
    v_line.fill.solid()
    v_line.fill.fore_color.rgb = COLOR_LINE
    v_line.line.fill.background()


def build_slide_05(prs):
    """Slide 5: Từ vựng bổ trợ trong Chương 2 (Trang 72–81)"""
    slide = create_content_slide_base(prs, "3. Từ vựng giao tiếp & động từ trong bài")

    box = slide.shapes.add_textbox(MARGIN_LEFT, Inches(1.48), CONTENT_WIDTH, Inches(4.1))
    tf = box.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0

    nouns = [
        ("저", "tôi"), ("제", "của tôi"), ("이름", "tên"), ("국적", "quốc tịch"),
        ("사람", "người"), ("여기", "ở đây"), ("여러분", "các bạn / quý vị")
    ]
    verbs = [
        ("앉다", "ngồi"), ("가르치다", "dạy"), ("기다리다", "đợi"),
        ("입다", "mặc"), ("웃다", "cười"), ("사진을 찍다", "chụp ảnh")
    ]

    p_nh = tf.paragraphs[0]
    p_nh.space_after = Pt(6)
    add_styled_run(p_nh, "•  Danh từ & Đại từ:", Pt(21), color=COLOR_ACCENT_1, bold=True)

    p_n = tf.add_paragraph()
    p_n.line_spacing = 1.4
    p_n.space_after = Pt(22)
    add_styled_run(p_n, "   ", Pt(20))
    for i, (kr, vi) in enumerate(nouns):
        add_styled_run(p_n, f"{kr} ", Pt(23), color=COLOR_ACCENT_1, bold=True, is_korean=True)
        add_styled_run(p_n, f"({vi})", Pt(19), color=COLOR_PRIMARY_TEXT)
        if i < len(nouns) - 1:
            add_styled_run(p_n, "  |  ", Pt(19), color=COLOR_LINE)

    p_vh = tf.add_paragraph()
    p_vh.space_after = Pt(6)
    add_styled_run(p_vh, "•  Động từ:", Pt(21), color=COLOR_ACCENT_2, bold=True)

    p_v = tf.add_paragraph()
    p_v.line_spacing = 1.4
    add_styled_run(p_v, "   ", Pt(20))
    for i, (kr, vi) in enumerate(verbs):
        add_styled_run(p_v, f"{kr} ", Pt(23), color=COLOR_ACCENT_1, bold=True, is_korean=True)
        add_styled_run(p_v, f"({vi})", Pt(19), color=COLOR_PRIMARY_TEXT)
        if i < len(verbs) - 1:
            add_styled_run(p_v, "  |  ", Pt(19), color=COLOR_LINE)

    tip_lines = [[
        ("저는", COLOR_ACCENT_1, True, True),
        (" = Tôi (thì)...   /   ", COLOR_PRIMARY_TEXT, False, False),
        ("제 이름은", COLOR_ACCENT_1, True, True),
        (" = Tên của tôi (thì)...", COLOR_PRIMARY_TEXT, False, False)
    ]]
    add_tip_box(slide, tip_lines, top=Inches(5.9), height=Inches(0.95), label="Lưu ý phân biệt nhanh")


def build_slide_06(prs):
    """Slide 6: Đàm thoại mẫu – Giới thiệu bản thân (Trang 72)"""
    slide = create_content_slide_base(
        prs,
        "4. Đàm thoại: Làm quen & Mời ngồi",
        "Cho học sinh thay tên thật, quốc tịch (베트남 사람) và nghề nghiệp của mình để tập giới thiệu trước lớp."
    )

    # 1 khối nền màu nhạt (không viền) cho đoạn hội thoại
    dlg_box = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE,
        MARGIN_LEFT, Inches(1.55), CONTENT_WIDTH, Inches(5.05)
    )
    dlg_box.fill.solid()
    dlg_box.fill.fore_color.rgb = COLOR_MINT_BG
    dlg_box.line.fill.background()

    tf = dlg_box.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    tf.margin_left = Inches(0.35)
    tf.margin_right = Inches(0.35)
    tf.margin_top = Inches(0.2)
    tf.margin_bottom = Inches(0.2)

    dialogue = [
        ("승희:", "안녕하십니까? 제 이름은 한승희입니다.", "Xin chào. Tên tôi là Han Seung-hee."),
        ("왕핑:", "안녕하십니까? 저는 왕핑입니다. 중국 사람입니다.", "Xin chào. Tôi là Wang Ping. Tôi là người Trung Quốc."),
        ("승희:", "만나서 반갑습니다. 여기 앉으십시오.", "Rất vui được gặp bạn. Mời bạn ngồi ở đây."),
        ("왕핑:", "네, 감사합니다.", "Vâng, cảm ơn bạn.")
    ]

    for i, (speaker, kr_txt, vi_txt) in enumerate(dialogue):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.line_spacing = 1.3
        p.space_after = Pt(18)

        add_styled_run(p, f"{speaker}  ", Pt(22), color=COLOR_ACCENT_1, bold=True, is_korean=True)
        add_styled_run(p, kr_txt, Pt(22), color=COLOR_PRIMARY_TEXT, bold=True, is_korean=True)
        add_styled_run(p, f"\n            ({vi_txt})", Pt(18), color=COLOR_PRIMARY_TEXT, italic=True, is_korean=False)


def build_slide_07(prs):
    """Slide 7: Ngữ pháp 1 – Trợ từ chủ đề 은/는 (Trang 73)"""
    slide = create_content_slide_base(prs, "5. Ngữ pháp 1: Danh từ + 은/는")

    box = slide.shapes.add_textbox(MARGIN_LEFT, Inches(1.45), CONTENT_WIDTH, Inches(5.4))
    tf = box.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0

    p1 = tf.paragraphs[0]
    p1.line_spacing = 1.3
    p1.space_after = Pt(14)
    add_styled_run(p1, "•  Gắn sau chủ ngữ để báo hiệu ", Pt(20), color=COLOR_PRIMARY_TEXT)
    add_styled_run(p1, "\"Tôi đang nói về người/vật này đây\"", Pt(20), color=COLOR_ACCENT_1, bold=True)
    add_styled_run(p1, " (dịch nôm na là ", Pt(20), color=COLOR_PRIMARY_TEXT)
    add_styled_run(p1, "thì, là", Pt(20), color=COLOR_PRIMARY_TEXT, italic=True)
    add_styled_run(p1, ").", Pt(20), color=COLOR_PRIMARY_TEXT)

    p_hd1 = tf.add_paragraph()
    p_hd1.space_after = Pt(8)
    add_styled_run(p_hd1, "Quy tắc gắn:", Pt(21), color=COLOR_ACCENT_1, bold=True)

    p_r1 = tf.add_paragraph()
    p_r1.line_spacing = 1.3
    p_r1.space_after = Pt(6)
    add_styled_run(p_r1, "•  Danh từ ", Pt(20), color=COLOR_PRIMARY_TEXT)
    add_styled_run(p_r1, "CÓ", Pt(20), color=COLOR_ACCENT_2, bold=True)
    add_styled_run(p_r1, " phụ âm cuối (batchim)  →  gắn ", Pt(20), color=COLOR_PRIMARY_TEXT)
    add_styled_run(p_r1, "은", Pt(22), color=COLOR_ACCENT_1, bold=True, is_korean=True)
    add_styled_run(p_r1, "   (", Pt(20), color=COLOR_PRIMARY_TEXT)
    add_styled_run(p_r1, "이름", Pt(21), color=COLOR_ACCENT_1, is_korean=True)
    add_styled_run(p_r1, " → ", Pt(20), color=COLOR_COVER_ACCENT, bold=True)
    add_styled_run(p_r1, "이름은", Pt(22), color=COLOR_ACCENT_1, bold=True, is_korean=True)
    add_styled_run(p_r1, ")", Pt(20), color=COLOR_PRIMARY_TEXT)

    p_r2 = tf.add_paragraph()
    p_r2.line_spacing = 1.3
    p_r2.space_after = Pt(22)
    add_styled_run(p_r2, "•  Danh từ ", Pt(20), color=COLOR_PRIMARY_TEXT)
    add_styled_run(p_r2, "KHÔNG có", Pt(20), color=COLOR_ACCENT_2, bold=True)
    add_styled_run(p_r2, " phụ âm cuối (batchim)  →  gắn ", Pt(20), color=COLOR_PRIMARY_TEXT)
    add_styled_run(p_r2, "는", Pt(22), color=COLOR_ACCENT_1, bold=True, is_korean=True)
    add_styled_run(p_r2, "   (", Pt(20), color=COLOR_PRIMARY_TEXT)
    add_styled_run(p_r2, "저", Pt(21), color=COLOR_ACCENT_1, is_korean=True)
    add_styled_run(p_r2, " → ", Pt(20), color=COLOR_COVER_ACCENT, bold=True)
    add_styled_run(p_r2, "저는", Pt(22), color=COLOR_ACCENT_1, bold=True, is_korean=True)
    add_styled_run(p_r2, ")", Pt(20), color=COLOR_PRIMARY_TEXT)

    p_hd2 = tf.add_paragraph()
    p_hd2.space_after = Pt(8)
    add_styled_run(p_hd2, "Ví dụ mẫu:", Pt(21), color=COLOR_ACCENT_1, bold=True)

    examples = [
        ("저는 한국 사람입니다.", "Tôi là người Hàn Quốc."),
        ("제 이름은 김수진입니다.", "Tên tôi là Kim Su-jin."),
        ("제 친구는 학생입니다.", "Bạn của tôi là học sinh.")
    ]
    for kr_s, vi_s in examples:
        p_ex = tf.add_paragraph()
        p_ex.line_spacing = 1.3
        p_ex.space_after = Pt(8)
        add_styled_run(p_ex, f"•  {kr_s}  ", Pt(23), color=COLOR_ACCENT_1, bold=True, is_korean=True)
        add_styled_run(p_ex, f"({vi_s})", Pt(20), color=COLOR_PRIMARY_TEXT)


def build_slide_08(prs):
    """Slide 8: Trang bìa Buổi 7"""
    topics = [
        "Ngữ pháp 2: Thể tôn trọng -(으)시-",
        "Ngữ pháp 3: Câu mời / đề nghị lịch sự -(으)십시오",
        "Quy tắc phát âm: Nối âm với 은 / 이",
        "Văn hóa xưng hô của người Hàn Quốc"
    ]
    note = "Kiểm tra nhanh bài cũ 5 phút bằng cách gọi 3 học viên tự giới thiệu tên, quốc tịch, nghề nghiệp."
    create_cover_slide(
        prs,
        "CHƯƠNG 2: 저는 왕핑입니다 – BUỔI 7",
        "Thể tôn trọng -(으)시-, Câu mời -(으)십시오, Nối âm & Văn hóa xưng hô",
        topics,
        note
    )


def build_slide_09(prs):
    """Slide 9: Ngữ pháp 2 – Thể tôn trọng -(으)시- (Trang 74)"""
    slide = create_content_slide_base(prs, "1. Ngữ pháp 2: Động từ / Tính từ + -(으)시-")

    box = slide.shapes.add_textbox(MARGIN_LEFT, Inches(1.42), CONTENT_WIDTH, Inches(4.15))
    tf = box.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0

    p1 = tf.paragraphs[0]
    p1.line_spacing = 1.3
    p1.space_after = Pt(14)
    add_styled_run(p1, "•  Thêm ", Pt(20), color=COLOR_PRIMARY_TEXT)
    add_styled_run(p1, "시", Pt(22), color=COLOR_ACCENT_1, bold=True, is_korean=True)
    add_styled_run(p1, " hoặc ", Pt(20), color=COLOR_PRIMARY_TEXT)
    add_styled_run(p1, "으시", Pt(22), color=COLOR_ACCENT_1, bold=True, is_korean=True)
    add_styled_run(p1, " vào giữa động/tính từ khi nói về ", Pt(20), color=COLOR_PRIMARY_TEXT)
    add_styled_run(p1, "người lớn tuổi, thầy cô, cấp trên", Pt(20), color=COLOR_ACCENT_1, bold=True)
    add_styled_run(p1, " để tỏ lòng kính trọng.", Pt(20), color=COLOR_PRIMARY_TEXT)

    p_hd = tf.add_paragraph()
    p_hd.space_after = Pt(8)
    add_styled_run(p_hd, "Quy tắc gắn (sau khi bỏ 다):", Pt(21), color=COLOR_ACCENT_1, bold=True)

    p_r1 = tf.add_paragraph()
    p_r1.line_spacing = 1.3
    p_r1.space_after = Pt(10)
    add_styled_run(p_r1, "•  ", Pt(20), color=COLOR_PRIMARY_TEXT)
    add_styled_run(p_r1, "KHÔNG", Pt(20), color=COLOR_ACCENT_2, bold=True)
    add_styled_run(p_r1, " có batchim  →  gắn ", Pt(20), color=COLOR_PRIMARY_TEXT)
    add_styled_run(p_r1, "-시-", Pt(21), color=COLOR_ACCENT_1, bold=True, is_korean=True)
    add_styled_run(p_r1, "   (", Pt(19), color=COLOR_PRIMARY_TEXT)
    add_styled_run(p_r1, "가다", Pt(21), color=COLOR_ACCENT_1, is_korean=True)
    add_styled_run(p_r1, " → ", Pt(19), color=COLOR_COVER_ACCENT, bold=True)
    add_styled_run(p_r1, "가 + 시 + ㅂ니다", Pt(20), color=COLOR_PRIMARY_TEXT, is_korean=True)
    add_styled_run(p_r1, " = ", Pt(19), color=COLOR_PRIMARY_TEXT)
    add_styled_run(p_r1, "가십니다", Pt(22), color=COLOR_ACCENT_1, bold=True, is_korean=True)
    add_styled_run(p_r1, ")", Pt(19), color=COLOR_PRIMARY_TEXT)

    p_r2 = tf.add_paragraph()
    p_r2.line_spacing = 1.3
    add_styled_run(p_r2, "•  ", Pt(20), color=COLOR_PRIMARY_TEXT)
    add_styled_run(p_r2, "CÓ", Pt(20), color=COLOR_ACCENT_2, bold=True)
    add_styled_run(p_r2, " batchim  →  gắn ", Pt(20), color=COLOR_PRIMARY_TEXT)
    add_styled_run(p_r2, "-으시-", Pt(21), color=COLOR_ACCENT_1, bold=True, is_korean=True)
    add_styled_run(p_r2, "   (", Pt(19), color=COLOR_PRIMARY_TEXT)
    add_styled_run(p_r2, "앉다", Pt(21), color=COLOR_ACCENT_1, is_korean=True)
    add_styled_run(p_r2, " → ", Pt(19), color=COLOR_COVER_ACCENT, bold=True)
    add_styled_run(p_r2, "앉 + 으시 + ㅂ니다", Pt(20), color=COLOR_PRIMARY_TEXT, is_korean=True)
    add_styled_run(p_r2, " = ", Pt(19), color=COLOR_PRIMARY_TEXT)
    add_styled_run(p_r2, "앉으십니다", Pt(22), color=COLOR_ACCENT_1, bold=True, is_korean=True)
    add_styled_run(p_r2, ")", Pt(19), color=COLOR_PRIMARY_TEXT)

    # 2 Lưu ý quan trọng (Bôi đỏ nổi bật trong 1 hộp nền nhạt)
    warn_lines = [
        [
            ("1. ", COLOR_ACCENT_2, True, False),
            ("Không bao giờ", COLOR_ACCENT_2, True, False),
            (" tự gắn -(으)시- khi nói về bản thân mình.", COLOR_PRIMARY_TEXT, False, False)
        ],
        [
            ("2. Từ đặc biệt: ", COLOR_ACCENT_2, True, False),
            ("Động từ ", COLOR_PRIMARY_TEXT, False, False),
            ("있다", COLOR_ACCENT_1, True, True),
            (" (có / ở) đổi hẳn thành ", COLOR_PRIMARY_TEXT, False, False),
            ("계시다 (계십니다)", COLOR_ACCENT_2, True, True),
            (" khi kính trọng.", COLOR_PRIMARY_TEXT, False, False)
        ]
    ]
    add_tip_box(slide, warn_lines, top=Inches(5.5), height=Inches(1.35), label="2 Lưu ý quan trọng")


def build_slide_10(prs):
    """Slide 10: Ngữ pháp 3 – Câu mời / đề nghị -(으)십시오 (Trang 75)"""
    slide = create_content_slide_base(prs, "2. Ngữ pháp 3: Động từ + -(으)십시오")

    box = slide.shapes.add_textbox(MARGIN_LEFT, Inches(1.45), CONTENT_WIDTH, Inches(5.4))
    tf = box.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0

    p1 = tf.paragraphs[0]
    p1.line_spacing = 1.3
    p1.space_after = Pt(14)
    add_styled_run(p1, "•  Nghĩa là ", Pt(20), color=COLOR_PRIMARY_TEXT)
    add_styled_run(p1, "\"Mời... / Hãy...\"", Pt(20), color=COLOR_ACCENT_2, bold=True)
    add_styled_run(p1, ", dùng khi đề nghị hoặc mời người khác làm gì một cách lịch sự.", Pt(20), color=COLOR_PRIMARY_TEXT)

    p_hd1 = tf.add_paragraph()
    p_hd1.space_after = Pt(8)
    add_styled_run(p_hd1, "Quy tắc gắn (sau khi bỏ 다):", Pt(21), color=COLOR_ACCENT_1, bold=True)

    p_r1 = tf.add_paragraph()
    p_r1.line_spacing = 1.3
    p_r1.space_after = Pt(6)
    add_styled_run(p_r1, "•  ", Pt(20), color=COLOR_PRIMARY_TEXT)
    add_styled_run(p_r1, "KHÔNG", Pt(20), color=COLOR_ACCENT_2, bold=True)
    add_styled_run(p_r1, " có batchim  →  gắn ", Pt(20), color=COLOR_PRIMARY_TEXT)
    add_styled_run(p_r1, "-십시오", Pt(22), color=COLOR_ACCENT_1, bold=True, is_korean=True)
    add_styled_run(p_r1, "   (", Pt(19), color=COLOR_PRIMARY_TEXT)
    add_styled_run(p_r1, "가다", Pt(21), color=COLOR_ACCENT_1, is_korean=True)
    add_styled_run(p_r1, " → ", Pt(19), color=COLOR_COVER_ACCENT, bold=True)
    add_styled_run(p_r1, "가십시오", Pt(22), color=COLOR_ACCENT_1, bold=True, is_korean=True)
    add_styled_run(p_r1, " – Mời đi)", Pt(19), color=COLOR_PRIMARY_TEXT)

    p_r2 = tf.add_paragraph()
    p_r2.line_spacing = 1.3
    p_r2.space_after = Pt(22)
    add_styled_run(p_r2, "•  ", Pt(20), color=COLOR_PRIMARY_TEXT)
    add_styled_run(p_r2, "CÓ", Pt(20), color=COLOR_ACCENT_2, bold=True)
    add_styled_run(p_r2, " batchim  →  gắn ", Pt(20), color=COLOR_PRIMARY_TEXT)
    add_styled_run(p_r2, "-으십시오", Pt(22), color=COLOR_ACCENT_1, bold=True, is_korean=True)
    add_styled_run(p_r2, "   (", Pt(19), color=COLOR_PRIMARY_TEXT)
    add_styled_run(p_r2, "앉다", Pt(21), color=COLOR_ACCENT_1, is_korean=True)
    add_styled_run(p_r2, " → ", Pt(19), color=COLOR_COVER_ACCENT, bold=True)
    add_styled_run(p_r2, "앉으십시오", Pt(22), color=COLOR_ACCENT_1, bold=True, is_korean=True)
    add_styled_run(p_r2, " – Mời ngồi)", Pt(19), color=COLOR_PRIMARY_TEXT)

    p_hd2 = tf.add_paragraph()
    p_hd2.space_after = Pt(8)
    add_styled_run(p_hd2, "Ví dụ mẫu:", Pt(21), color=COLOR_ACCENT_1, bold=True)

    examples = [
        ("여기 앉으십시오.", "Mời ngồi ở đây."),
        ("책을 읽으십시오.", "Mời đọc sách."),
        ("한국어를 공부하십시오.", "Hãy học tiếng Hàn.")
    ]
    for kr_s, vi_s in examples:
        p_ex = tf.add_paragraph()
        p_ex.line_spacing = 1.3
        p_ex.space_after = Pt(8)
        add_styled_run(p_ex, f"•  {kr_s}  ", Pt(23), color=COLOR_ACCENT_1, bold=True, is_korean=True)
        add_styled_run(p_ex, f"({vi_s})", Pt(20), color=COLOR_PRIMARY_TEXT)


def build_slide_11(prs):
    """Slide 11: Luyện tập nhanh – Chuyển đổi Thể tôn trọng & Câu mời (Trang 74–75)"""
    slide = create_content_slide_base(
        prs,
        "Thực hành chia động từ tại lớp",
        "Nhắc học sinh lưu ý 읽으십니다 đọc nối âm thành [일그심니다]."
    )

    table_shape = slide.shapes.add_table(5, 3, MARGIN_LEFT, Inches(1.55), CONTENT_WIDTH, Inches(4.6))
    table = table_shape.table
    table.columns[0].width = Inches(3.5)
    table.columns[1].width = Inches(4.116)
    table.columns[2].width = Inches(4.117)

    headers = [
        "Động từ gốc",
        "Thể tôn trọng (-(으)십니다)",
        "Câu mời (-(으)십시오)"
    ]

    rows_data = [
        (("보다", " (xem)"), "보십니다", "보십시오"),
        (("기다리다", " (đợi)"), "기다리십니다", "기다리십시오"),
        (("읽다", " (đọc)"), "읽으십니다", "읽으십시오"),
        (("찾다", " (tìm)"), "찾으십니다", "찾으십시오")
    ]

    # Header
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
        set_p_text(p, h_text, font_size=Pt(19), bold=True, color=COLOR_PRIMARY_TEXT, is_korean=False)

    # Rows
    for r_idx, ((kr_v, vi_v), hon_form, imp_form) in enumerate(rows_data, start=1):
        for c_idx in range(3):
            cell = table.cell(r_idx, c_idx)
            cell.fill.solid()
            cell.fill.fore_color.rgb = COLOR_BG_CONTENT
            set_cell_border(cell, bottom=(COLOR_TABLE_BORDER, 12700))
            tf = cell.text_frame
            tf.word_wrap = True
            tf.vertical_anchor = MSO_ANCHOR.MIDDLE
            p = tf.paragraphs[0]
            p.alignment = PP_ALIGN.CENTER

            if c_idx == 0:
                add_styled_run(p, kr_v, Pt(22), color=COLOR_ACCENT_1, bold=True, is_korean=True)
                add_styled_run(p, vi_v, Pt(18), color=COLOR_PRIMARY_TEXT, is_korean=False)
            elif c_idx == 1:
                add_styled_run(p, hon_form, Pt(24), color=COLOR_ACCENT_1, bold=True, is_korean=True)
            else:
                add_styled_run(p, imp_form, Pt(24), color=COLOR_ACCENT_2, bold=True, is_korean=True)


def build_slide_12(prs):
    """Slide 12: Quy tắc phát âm – Nối âm với 은 / 이 (Trang 79)"""
    slide = create_content_slide_base(prs, "3. Quy tắc phát âm: Nối phụ âm cuối sang ㅇ")

    # Mẹo nhớ ở trên (#F4EFE6, không viền)
    rule_lines = [[
        ("Khi danh từ có phụ âm cuối (batchim) đi kèm ", COLOR_PRIMARY_TEXT, False, False),
        ("은", COLOR_ACCENT_1, True, True),
        (" hoặc ", COLOR_PRIMARY_TEXT, False, False),
        ("이", COLOR_ACCENT_1, True, True),
        (", phụ âm cuối ", COLOR_PRIMARY_TEXT, False, False),
        ("đá thẳng sang thay chỗ cho ㅇ", COLOR_ACCENT_2, True, False),
        (".", COLOR_PRIMARY_TEXT, False, False)
    ]]
    add_tip_box(slide, rule_lines, top=Inches(1.45), height=Inches(0.95), label="Mẹo nhớ")

    words_col1 = [
        ("이름은", "[이르믄]"),
        ("선생님은", "[선생니믄]"),
        ("사전은", "[사저는]")
    ]
    words_col2 = [
        ("사람은", "[사라믄]"),
        ("책이", "[채기]"),
        ("한국어", "[한구거]")
    ]

    for c_idx, w_list in enumerate((words_col1, words_col2)):
        left_x = MARGIN_LEFT + c_idx * Inches(6.0)
        w_box = slide.shapes.add_textbox(left_x, Inches(2.75), Inches(5.7), Inches(3.8))
        tf_w = w_box.text_frame
        tf_w.word_wrap = True
        tf_w.margin_left = tf_w.margin_top = 0

        for i, (kr, pron) in enumerate(w_list):
            p = tf_w.paragraphs[0] if i == 0 else tf_w.add_paragraph()
            p.line_spacing = 1.35
            p.space_after = Pt(22)
            add_styled_run(p, f"•  {kr}  ", Pt(26), color=COLOR_ACCENT_1, bold=True, is_korean=True)
            add_styled_run(p, "→  đọc là  ", Pt(20), color=COLOR_PRIMARY_TEXT)
            add_styled_run(p, pron, Pt(25), color=COLOR_ACCENT_2, bold=True, is_korean=True)


def build_slide_13(prs):
    """Slide 13: Tìm hiểu văn hóa – Cách xưng hô của người Hàn (Trang 80)"""
    slide = create_content_slide_base(prs, "4. Văn hóa xưng hô ở Hàn Quốc")

    box = slide.shapes.add_textbox(MARGIN_LEFT, Inches(1.5), CONTENT_WIDTH, Inches(5.3))
    tf = box.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0

    # Quy tắc 1
    p1 = tf.paragraphs[0]
    p1.line_spacing = 1.3
    p1.space_after = Pt(18)
    add_styled_run(p1, "1. Bạn bè đồng trang lứa thân thiết: ", Pt(21), color=COLOR_ACCENT_1, bold=True)
    add_styled_run(p1, "Gọi bằng ", Pt(20), color=COLOR_PRIMARY_TEXT)
    add_styled_run(p1, "Tên riêng", Pt(20), color=COLOR_ACCENT_1, bold=True)
    add_styled_run(p1, " (ví dụ: ", Pt(20), color=COLOR_PRIMARY_TEXT)
    add_styled_run(p1, "민수", Pt(21), color=COLOR_ACCENT_1, bold=True, is_korean=True)
    add_styled_run(p1, ").", Pt(20), color=COLOR_PRIMARY_TEXT)

    # Quy tắc 2
    p2 = tf.add_paragraph()
    p2.line_spacing = 1.3
    p2.space_after = Pt(6)
    add_styled_run(p2, "2. Đồng nghiệp / Người ngang hàng / Cấp dưới: ", Pt(21), color=COLOR_ACCENT_1, bold=True)
    add_styled_run(p2, "Gọi ", Pt(20), color=COLOR_PRIMARY_TEXT)
    add_styled_run(p2, "Tên riêng + 씨", Pt(21), color=COLOR_ACCENT_1, bold=True)
    add_styled_run(p2, " (ví dụ: ", Pt(20), color=COLOR_PRIMARY_TEXT)
    add_styled_run(p2, "민수 씨", Pt(21), color=COLOR_ACCENT_1, bold=True, is_korean=True)
    add_styled_run(p2, ") hoặc ", Pt(20), color=COLOR_PRIMARY_TEXT)
    add_styled_run(p2, "Họ tên đầy đủ + 씨", Pt(21), color=COLOR_ACCENT_1, bold=True)
    add_styled_run(p2, " (", Pt(20), color=COLOR_PRIMARY_TEXT)
    add_styled_run(p2, "김민수 씨", Pt(21), color=COLOR_ACCENT_1, bold=True, is_korean=True)
    add_styled_run(p2, ").", Pt(20), color=COLOR_PRIMARY_TEXT)

    p2_warn = tf.add_paragraph()
    p2_warn.line_spacing = 1.3
    p2_warn.space_after = Pt(18)
    add_styled_run(p2_warn, "     • Cấm kỵ: ", Pt(20), color=COLOR_ACCENT_2, bold=True, italic=True)
    add_styled_run(p2_warn, "Không gọi ", Pt(20), color=COLOR_PRIMARY_TEXT)
    add_styled_run(p2_warn, "Họ + 씨", Pt(20), color=COLOR_ACCENT_2, bold=True)
    add_styled_run(p2_warn, " (ví dụ: không gọi ", Pt(20), color=COLOR_PRIMARY_TEXT)
    add_styled_run(p2_warn, "김 씨", Pt(21), color=COLOR_ACCENT_2, bold=True, is_korean=True)
    add_styled_run(p2_warn, ", bị coi là thiếu tôn trọng).", Pt(20), color=COLOR_PRIMARY_TEXT)

    # Quy tắc 3
    p3 = tf.add_paragraph()
    p3.line_spacing = 1.3
    add_styled_run(p3, "3. Người lớn tuổi / Cấp trên / Thầy cô: ", Pt(21), color=COLOR_ACCENT_1, bold=True)
    add_styled_run(p3, "Gọi ", Pt(20), color=COLOR_PRIMARY_TEXT)
    add_styled_run(p3, "Chức vụ / Nghề nghiệp + 님", Pt(21), color=COLOR_ACCENT_1, bold=True)
    add_styled_run(p3, " (ví dụ: ", Pt(20), color=COLOR_PRIMARY_TEXT)
    add_styled_run(p3, "선생님", Pt(21), color=COLOR_ACCENT_1, bold=True, is_korean=True)
    add_styled_run(p3, " Thầy/Cô, ", Pt(20), color=COLOR_PRIMARY_TEXT)
    add_styled_run(p3, "이 사장님", Pt(21), color=COLOR_ACCENT_1, bold=True, is_korean=True)
    add_styled_run(p3, " Giám đốc Lee).", Pt(20), color=COLOR_PRIMARY_TEXT)


def build_slide_14(prs):
    """Slide 14: Tổng kết Chương 2 & Bài tập trên Website"""
    slide = create_content_slide_base(prs, "Tổng kết Chương 2 – Luyện tập tại nhà")

    box = slide.shapes.add_textbox(MARGIN_LEFT, Inches(1.45), CONTENT_WIDTH, Inches(5.3))
    tf = box.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0

    p_hd1 = tf.paragraphs[0]
    p_hd1.space_after = Pt(10)
    add_styled_run(p_hd1, "Tóm tắt 3 điểm cốt lõi:", Pt(22), color=COLOR_ACCENT_1, bold=True)

    p1 = tf.add_paragraph()
    p1.line_spacing = 1.3
    p1.space_after = Pt(8)
    add_styled_run(p1, "•  Từ vựng 5 châu lục, tên các nước, nghề nghiệp.", Pt(20), color=COLOR_PRIMARY_TEXT)

    p2 = tf.add_paragraph()
    p2.line_spacing = 1.3
    p2.space_after = Pt(8)
    add_styled_run(p2, "•  Trợ từ chủ đề ", Pt(20), color=COLOR_PRIMARY_TEXT)
    add_styled_run(p2, "은/는", Pt(21), color=COLOR_ACCENT_1, bold=True, is_korean=True)
    add_styled_run(p2, ", kính ngữ ", Pt(20), color=COLOR_PRIMARY_TEXT)
    add_styled_run(p2, "-(으)시-", Pt(21), color=COLOR_ACCENT_1, bold=True, is_korean=True)
    add_styled_run(p2, " (", Pt(20), color=COLOR_PRIMARY_TEXT)
    add_styled_run(p2, "계십니다", Pt(21), color=COLOR_ACCENT_1, bold=True, is_korean=True)
    add_styled_run(p2, "), câu mời ", Pt(20), color=COLOR_PRIMARY_TEXT)
    add_styled_run(p2, "-(으)십시오", Pt(21), color=COLOR_ACCENT_1, bold=True, is_korean=True)
    add_styled_run(p2, ".", Pt(20), color=COLOR_PRIMARY_TEXT)

    p3 = tf.add_paragraph()
    p3.line_spacing = 1.3
    p3.space_after = Pt(24)
    add_styled_run(p3, "•  Xưng hô đúng: ", Pt(20), color=COLOR_PRIMARY_TEXT)
    add_styled_run(p3, "Tên + 씨", Pt(21), color=COLOR_ACCENT_1, bold=True)
    add_styled_run(p3, " (không gọi ", Pt(20), color=COLOR_PRIMARY_TEXT)
    add_styled_run(p3, "Họ + 씨", Pt(21), color=COLOR_ACCENT_2, bold=True)
    add_styled_run(p3, "), ", Pt(20), color=COLOR_PRIMARY_TEXT)
    add_styled_run(p3, "Chức vụ + 님", Pt(21), color=COLOR_ACCENT_1, bold=True)
    add_styled_run(p3, ".", Pt(20), color=COLOR_PRIMARY_TEXT)

    p_hd2 = tf.add_paragraph()
    p_hd2.space_after = Pt(10)
    add_styled_run(p_hd2, "Nhiệm vụ về nhà:", Pt(22), color=COLOR_ACCENT_2, bold=True)

    p_hw1 = tf.add_paragraph()
    p_hw1.line_spacing = 1.3
    p_hw1.space_after = Pt(8)
    add_styled_run(p_hw1, "1.  Viết đoạn văn ngắn tự giới thiệu bản thân theo mẫu Bài tập 3 (Trang 78) và làm phần ", Pt(20), color=COLOR_PRIMARY_TEXT)
    add_styled_run(p_hw1, "Tự học", Pt(20), color=COLOR_ACCENT_1, bold=True, italic=True)
    add_styled_run(p_hw1, " (Trang 81).", Pt(20), color=COLOR_PRIMARY_TEXT)

    p_hw2 = tf.add_paragraph()
    p_hw2.line_spacing = 1.3
    add_styled_run(p_hw2, "2.  Quét mã QR vào Website luyện Flashcard Quốc gia/Nghề nghiệp & làm trắc nghiệm Chương 2.", Pt(20), color=COLOR_PRIMARY_TEXT)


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
        build_slide_06, build_slide_07, build_slide_08, build_slide_09, build_slide_10,
        build_slide_11, build_slide_12, build_slide_13, build_slide_14
    ]

    print(f"Bắt đầu khởi tạo {len(slide_builders)} slide Chương 2...")
    for idx, builder in enumerate(slide_builders, start=1):
        builder(prs)
        print(f" - Đã tạo Slide {idx}")

    apply_global_font_rules(prs)

    output_dir = "output_pptx"
    os.makedirs(output_dir, exist_ok=True)
    output_path = os.path.join(output_dir, "Bai_02_Chapter2.pptx")

    prs.save(output_path)
    print(f"\nXuất file thành công! Đường dẫn: {output_path}")
    print(f"Tổng số slide: {len(prs.slides)}")


if __name__ == "__main__":
    main()
