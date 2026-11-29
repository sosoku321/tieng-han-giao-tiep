"""
Script tạo file PowerPoint Bai_04_Chapter4.pptx từ slides_md/slide_04_chapter4.md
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
        MARGIN_LEFT, Inches(1.3), Inches(0.9), Inches(0.08)
    )
    accent_bar.fill.solid()
    accent_bar.fill.fore_color.rgb = COLOR_COVER_ACCENT
    accent_bar.line.fill.background()

    tag_box = slide.shapes.add_textbox(MARGIN_LEFT, Inches(1.5), CONTENT_WIDTH, Inches(0.45))
    tf_tag = tag_box.text_frame
    tf_tag.word_wrap = True
    p_tag = tf_tag.paragraphs[0]
    set_p_text(p_tag, "GIÁO TRÌNH TIẾNG HÀN THỰC HÀNH 1 (TRANG 94 – 105)", font_size=Pt(16), bold=True, color=COLOR_COVER_ACCENT)

    title_box = slide.shapes.add_textbox(MARGIN_LEFT, Inches(2.05), CONTENT_WIDTH, Inches(1.1))
    tf_title = title_box.text_frame
    tf_title.word_wrap = True
    p_title = tf_title.paragraphs[0]
    set_p_text(p_title, title_text, font_size=Pt(36), bold=True, color=COLOR_COVER_TEXT)

    sub_box = slide.shapes.add_textbox(MARGIN_LEFT, Inches(3.2), CONTENT_WIDTH, Inches(0.65))
    tf_sub = sub_box.text_frame
    tf_sub.word_wrap = True
    p_sub = tf_sub.paragraphs[0]
    set_p_text(p_sub, subtitle_text.upper(), font_size=Pt(20), bold=True, color=COLOR_COVER_ACCENT)

    div_line = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE,
        MARGIN_LEFT, Inches(4.0), Inches(8.5), Inches(0.02)
    )
    div_line.fill.solid()
    div_line.fill.fore_color.rgb = COLOR_LINE
    div_line.line.fill.background()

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
    """Slide 1: Trang bìa Buổi 10"""
    topics = [
        "Từ vựng: Thành viên gia đình, Từ chỉ thị (2) & Động từ thường dùng",
        "Hội thoại giới thiệu người thân",
        "Ngữ pháp 1: Trợ từ tân ngữ 을/를"
    ]
    note = "Ôn nhanh 3 phút trợ từ 에 있다/없다 và câu rủ rê -(으)ㅂ시다 trước khi vào bài mới."
    create_cover_slide(
        prs,
        "CHƯƠNG 4: 이분이 누구입니까? (ĐÂY LÀ AI?) – BUỔI 10",
        "Từ vựng Gia đình – Động từ, Đàm thoại & Trợ từ 을/를",
        topics,
        note
    )


def build_slide_02(prs):
    """Slide 2: Từ vựng 1 – Thành viên gia đình (가족) (Trang 95)"""
    slide = create_content_slide_base(prs, "1. Các thành viên trong gia đình (가족)")

    box = slide.shapes.add_textbox(MARGIN_LEFT, Inches(1.45), CONTENT_WIDTH, Inches(5.3))
    tf = box.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0

    # Nhóm 1: Ông bà & Cha mẹ
    p_h1 = tf.paragraphs[0]
    p_h1.space_after = Pt(8)
    add_styled_run(p_h1, "•  Ông bà & Cha mẹ:", Pt(21), color=COLOR_ACCENT_1, bold=True)

    row1 = [("나", "Tôi"), ("할아버지", "Ông"), ("할머니", "Bà")]
    row2 = [("아버지", "Cha, bố"), ("어머니", "Mẹ")]

    for r_list, sp_after in ((row1, Pt(6)), (row2, Pt(22))):
        p_r = tf.add_paragraph()
        p_r.line_spacing = 1.3
        p_r.space_after = sp_after
        add_styled_run(p_r, "   ", Pt(20))
        for i, (kr, vi) in enumerate(r_list):
            add_styled_run(p_r, f"{kr} ", Pt(24), color=COLOR_ACCENT_1, bold=True, is_korean=True)
            add_styled_run(p_r, f"({vi})", Pt(20), color=COLOR_PRIMARY_TEXT)
            if i < len(r_list) - 1:
                add_styled_run(p_r, "   |   ", Pt(20), color=COLOR_LINE)

    # Nhóm 2: Anh chị em
    p_h2 = tf.add_paragraph()
    p_h2.space_after = Pt(10)
    add_styled_run(p_h2, "•  Anh chị em ", Pt(21), color=COLOR_ACCENT_1, bold=True)
    add_styled_run(p_h2, "(Lưu ý cách gọi khác nhau tùy người nói là Nam hay Nữ):", Pt(19), color=COLOR_ACCENT_2, bold=True)

    # Nam
    p_m = tf.add_paragraph()
    p_m.line_spacing = 1.35
    p_m.space_after = Pt(10)
    add_styled_run(p_m, "   -  Nếu người nói là ", Pt(20), color=COLOR_PRIMARY_TEXT)
    add_styled_run(p_m, "Nam (", Pt(20), color=COLOR_ACCENT_1, bold=True)
    add_styled_run(p_m, "남자", Pt(21), color=COLOR_ACCENT_1, bold=True, is_korean=True)
    add_styled_run(p_m, "):  ", Pt(20), color=COLOR_ACCENT_1, bold=True)
    add_styled_run(p_m, "Anh trai = ", Pt(20), color=COLOR_PRIMARY_TEXT)
    add_styled_run(p_m, "형", Pt(24), color=COLOR_ACCENT_2, bold=True, is_korean=True)
    add_styled_run(p_m, "   |   Chị gái = ", Pt(20), color=COLOR_PRIMARY_TEXT)
    add_styled_run(p_m, "누나", Pt(24), color=COLOR_ACCENT_2, bold=True, is_korean=True)

    # Nữ
    p_f = tf.add_paragraph()
    p_f.line_spacing = 1.35
    p_f.space_after = Pt(10)
    add_styled_run(p_f, "   -  Nếu người nói là ", Pt(20), color=COLOR_PRIMARY_TEXT)
    add_styled_run(p_f, "Nữ (", Pt(20), color=COLOR_ACCENT_1, bold=True)
    add_styled_run(p_f, "여자", Pt(21), color=COLOR_ACCENT_1, bold=True, is_korean=True)
    add_styled_run(p_f, "):    ", Pt(20), color=COLOR_ACCENT_1, bold=True)
    add_styled_run(p_f, "Anh trai = ", Pt(20), color=COLOR_PRIMARY_TEXT)
    add_styled_run(p_f, "오빠", Pt(24), color=COLOR_ACCENT_2, bold=True, is_korean=True)
    add_styled_run(p_f, "   |   Chị gái = ", Pt(20), color=COLOR_PRIMARY_TEXT)
    add_styled_run(p_f, "언니", Pt(24), color=COLOR_ACCENT_2, bold=True, is_korean=True)

    # Chung
    p_c = tf.add_paragraph()
    p_c.line_spacing = 1.35
    add_styled_run(p_c, "   -  Gọi chung cho cả Nam & Nữ:   ", Pt(20), color=COLOR_PRIMARY_TEXT)
    add_styled_run(p_c, "Em trai = ", Pt(20), color=COLOR_PRIMARY_TEXT)
    add_styled_run(p_c, "남동생", Pt(23), color=COLOR_ACCENT_1, bold=True, is_korean=True)
    add_styled_run(p_c, "   |   Em gái = ", Pt(20), color=COLOR_PRIMARY_TEXT)
    add_styled_run(p_c, "여동생", Pt(23), color=COLOR_ACCENT_1, bold=True, is_korean=True)


def build_slide_03(prs):
    """Slide 3: Từ vựng 2 – Từ chỉ thị (2) 이 / 그 / 저 (Trang 95)"""
    slide = create_content_slide_base(prs, "2. Từ chỉ thị 이 / 그 / 저 (Đi kèm danh từ)")

    table_shape = slide.shapes.add_table(4, 3, MARGIN_LEFT, Inches(1.5), CONTENT_WIDTH, Inches(4.0))
    table = table_shape.table
    table.columns[0].width = Inches(2.6)
    table.columns[1].width = Inches(3.2)
    table.columns[2].width = Inches(5.933)

    headers = [
        "Khoảng cách",
        "Chương 3 (Đứng một mình)",
        "Chương 4 (Bắt buộc + Danh từ phía sau)"
    ]

    rows_data = [
        ("Gần người nói", ("이것", " (Cái này)"), "이", [("이분", " vị này, "), ("이 사람", " người này")]),
        ("Gần người nghe", ("그것", " (Cái đó)"), "그", [("그분", " vị đó, "), ("그 책", " quyển sách đó")]),
        ("Xa cả 2 người", ("저것", " (Cái kia)"), "저", [("저분", " vị kia, "), ("저 학교", " trường kia")])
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
    for r_idx, (dist, (c3_kr, c3_vi), c4_det, c4_exs) in enumerate(rows_data, start=1):
        for c_idx in range(3):
            cell = table.cell(r_idx, c_idx)
            cell.fill.solid()
            cell.fill.fore_color.rgb = COLOR_BG_CONTENT
            set_cell_border(cell, bottom=(COLOR_TABLE_BORDER, 12700))
            tf = cell.text_frame
            tf.word_wrap = True
            tf.vertical_anchor = MSO_ANCHOR.MIDDLE
            p = tf.paragraphs[0]
            p.alignment = PP_ALIGN.LEFT if c_idx == 2 else PP_ALIGN.CENTER

            if c_idx == 0:
                add_styled_run(p, dist, Pt(19), color=COLOR_PRIMARY_TEXT, bold=True)
            elif c_idx == 1:
                add_styled_run(p, c3_kr, Pt(21), color=COLOR_ACCENT_1, bold=True, is_korean=True)
                add_styled_run(p, c3_vi, Pt(18), color=COLOR_PRIMARY_TEXT)
            else:
                add_styled_run(p, f"  {c4_det}", Pt(23), color=COLOR_ACCENT_2, bold=True, is_korean=True)
                add_styled_run(p, " + Danh từ  (", Pt(18), color=COLOR_PRIMARY_TEXT)
                for kr_w, vi_w in c4_exs:
                    add_styled_run(p, kr_w, Pt(19), color=COLOR_ACCENT_1, bold=True, is_korean=True)
                    add_styled_run(p, vi_w, Pt(18), color=COLOR_PRIMARY_TEXT)
                add_styled_run(p, ")", Pt(18), color=COLOR_PRIMARY_TEXT)

    tip_lines = [[
        ("Chữ ", COLOR_PRIMARY_TEXT, False, False),
        ("분", COLOR_ACCENT_1, True, True),
        (" nghĩa là ", COLOR_PRIMARY_TEXT, False, False),
        ("\"vị / người\"", COLOR_ACCENT_2, True, False),
        (" (dùng kính trọng thay cho ", COLOR_PRIMARY_TEXT, False, False),
        ("사람", COLOR_ACCENT_1, True, True),
        (").", COLOR_PRIMARY_TEXT, False, False)
    ]]
    add_tip_box(slide, tip_lines, top=Inches(5.9), height=Inches(0.95), label="Mẹo nhớ")


def build_slide_04(prs):
    """Slide 4: Từ vựng 3 – Động từ cơ bản (동사) (Trang 95)"""
    slide = create_content_slide_base(prs, "3. Các động từ thường dùng (동사)")

    box = slide.shapes.add_textbox(MARGIN_LEFT, Inches(1.42), CONTENT_WIDTH, Inches(5.4))
    tf = box.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0

    # Nhóm 1
    p_h1 = tf.paragraphs[0]
    p_h1.space_after = Pt(6)
    add_styled_run(p_h1, "•  Di chuyển & Tư thế:", Pt(21), color=COLOR_ACCENT_1, bold=True)

    p_g1 = tf.add_paragraph()
    p_g1.line_spacing = 1.35
    p_g1.space_after = Pt(18)
    add_styled_run(p_g1, "   ", Pt(20))
    add_styled_run(p_g1, "가다 ", Pt(23), color=COLOR_ACCENT_1, bold=True, is_korean=True)
    add_styled_run(p_g1, "(Đi) ", Pt(19), color=COLOR_PRIMARY_TEXT)
    add_styled_run(p_g1, "↔ ", Pt(20), color=COLOR_COVER_ACCENT, bold=True)
    add_styled_run(p_g1, "오다 ", Pt(23), color=COLOR_ACCENT_1, bold=True, is_korean=True)
    add_styled_run(p_g1, "(Đến)     |     ", Pt(19), color=COLOR_PRIMARY_TEXT)
    add_styled_run(p_g1, "앉다 ", Pt(23), color=COLOR_ACCENT_1, bold=True, is_korean=True)
    add_styled_run(p_g1, "(Ngồi) ", Pt(19), color=COLOR_PRIMARY_TEXT)
    add_styled_run(p_g1, "↔ ", Pt(20), color=COLOR_COVER_ACCENT, bold=True)
    add_styled_run(p_g1, "서다 ", Pt(23), color=COLOR_ACCENT_1, bold=True, is_korean=True)
    add_styled_run(p_g1, "(Đứng)", Pt(19), color=COLOR_PRIMARY_TEXT)

    # Nhóm 2
    p_h2 = tf.add_paragraph()
    p_h2.space_after = Pt(6)
    add_styled_run(p_h2, "•  Học tập & Giảng dạy:", Pt(21), color=COLOR_ACCENT_1, bold=True)

    p_g2a = tf.add_paragraph()
    p_g2a.line_spacing = 1.35
    p_g2a.space_after = Pt(4)
    add_styled_run(p_g2a, "   ", Pt(20))
    add_styled_run(p_g2a, "가르치다 ", Pt(23), color=COLOR_ACCENT_1, bold=True, is_korean=True)
    add_styled_run(p_g2a, "(Giảng dạy) ", Pt(19), color=COLOR_PRIMARY_TEXT)
    add_styled_run(p_g2a, "↔ ", Pt(20), color=COLOR_COVER_ACCENT, bold=True)
    add_styled_run(p_g2a, "배우다 ", Pt(23), color=COLOR_ACCENT_1, bold=True, is_korean=True)
    add_styled_run(p_g2a, "(Học)", Pt(19), color=COLOR_PRIMARY_TEXT)

    p_g2b = tf.add_paragraph()
    p_g2b.line_spacing = 1.35
    p_g2b.space_after = Pt(18)
    add_styled_run(p_g2b, "   ", Pt(20))
    for i, (kr, vi) in enumerate([("공부하다", "Học bài"), ("쓰다", "Viết"), ("일하다", "Làm việc")]):
        add_styled_run(p_g2b, f"{kr} ", Pt(23), color=COLOR_ACCENT_1, bold=True, is_korean=True)
        add_styled_run(p_g2b, f"({vi})", Pt(19), color=COLOR_PRIMARY_TEXT)
        if i < 2:
            add_styled_run(p_g2b, "   |   ", Pt(19), color=COLOR_LINE)

    # Nhóm 3
    p_h3 = tf.add_paragraph()
    p_h3.space_after = Pt(6)
    add_styled_run(p_h3, "•  Sinh hoạt hàng ngày:", Pt(21), color=COLOR_ACCENT_2, bold=True)

    row3a = [("먹다", "Ăn"), ("보다", "Xem, nhìn"), ("자다", "Ngủ")]
    row3b = [("운동하다", "Tập thể dục"), ("좋아하다", "Thích"), ("사다", "Mua")]

    for r_list, sp in ((row3a, Pt(6)), (row3b, Pt(0))):
        p_g3 = tf.add_paragraph()
        p_g3.line_spacing = 1.35
        p_g3.space_after = sp
        add_styled_run(p_g3, "   ", Pt(20))
        for i, (kr, vi) in enumerate(r_list):
            add_styled_run(p_g3, f"{kr} ", Pt(23), color=COLOR_ACCENT_1, bold=True, is_korean=True)
            add_styled_run(p_g3, f"({vi})", Pt(19), color=COLOR_PRIMARY_TEXT)
            if i < len(r_list) - 1:
                add_styled_run(p_g3, "   |   ", Pt(19), color=COLOR_LINE)


def build_slide_05(prs):
    """Slide 5: Từ vựng bổ trợ trong Chương 4 (Trang 96–105)"""
    slide = create_content_slide_base(prs, "4. Địa điểm, ngôn ngữ & từ vựng trong bài")

    # Cột 1: Địa điểm
    places = [
        ("대사관", "đại sứ quán"),
        ("박물관", "viện bảo tàng"),
        ("백화점", "trung tâm thương mại"),
        ("영화관", "rạp chiếu phim"),
        ("수영장", "hồ bơi"),
        ("대학교", "trường đại học")
    ]

    l_box = slide.shapes.add_textbox(MARGIN_LEFT, Inches(1.45), Inches(5.1), Inches(5.2))
    tf_l = l_box.text_frame
    tf_l.word_wrap = True
    tf_l.margin_left = tf_l.margin_top = 0

    p_lh = tf_l.paragraphs[0]
    p_lh.space_after = Pt(12)
    add_styled_run(p_lh, "•  Địa điểm:", Pt(21), color=COLOR_ACCENT_1, bold=True)

    for kr, vi in places:
        p = tf_l.add_paragraph()
        p.line_spacing = 1.3
        p.space_after = Pt(12)
        add_styled_run(p, f"   •  {kr}  ", Pt(23), color=COLOR_ACCENT_1, bold=True, is_korean=True)
        add_styled_run(p, f"({vi})", Pt(19), color=COLOR_PRIMARY_TEXT)

    # Đường kẻ dọc mảnh chia 2 cột
    v_line = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE,
        MARGIN_LEFT + Inches(5.25), Inches(1.5), Inches(0.015), Inches(5.1)
    )
    v_line.fill.solid()
    v_line.fill.fore_color.rgb = COLOR_LINE
    v_line.line.fill.background()

    # Cột 2: Danh từ & Từ khác
    others = [
        ("밥", "cơm"), ("점심", "bữa trưa"), ("영화", "phim"),
        ("신문", "báo"), ("옷", "quần áo"), ("취미", "sở thích"),
        ("외국인", "người nước ngoài"), ("지금", "bây giờ"),
        ("한국어", "tiếng Hàn"), ("일본어", "tiếng Nhật"), ("영어", "tiếng Anh")
    ]

    r_box = slide.shapes.add_textbox(MARGIN_LEFT + Inches(5.55), Inches(1.45), Inches(6.18), Inches(5.3))
    tf_r = r_box.text_frame
    tf_r.word_wrap = True
    tf_r.margin_left = tf_r.margin_top = 0

    p_rh = tf_r.paragraphs[0]
    p_rh.space_after = Pt(12)
    add_styled_run(p_rh, "•  Danh từ & Từ khác:", Pt(21), color=COLOR_ACCENT_2, bold=True)

    p_list = tf_r.add_paragraph()
    p_list.line_spacing = 1.45
    for i, (kr, vi) in enumerate(others):
        add_styled_run(p_list, f"{kr} ", Pt(21), color=COLOR_ACCENT_1, bold=True, is_korean=True)
        add_styled_run(p_list, f"({vi})", Pt(19), color=COLOR_PRIMARY_TEXT)
        if i < len(others) - 1:
            add_styled_run(p_list, "  |  ", Pt(19), color=COLOR_LINE)


def build_slide_06(prs):
    """Slide 6: Đàm thoại mẫu – Hỏi thăm về anh trai (Trang 96)"""
    slide = create_content_slide_base(
        prs,
        "5. Đàm thoại: Giới thiệu người thân",
        "Cho học sinh luyện thay thế 제 형 bằng 제 아버지, 제 언니, 제 친구 kèm địa điểm làm việc/học tập."
    )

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
        ("노민:", "사토루 씨, 이분이 누구입니까?", "Satoru, vị này là ai vậy?"),
        ("사토루:", "제 형입니다. 지금 중국에 있습니다.", "Anh ấy là anh trai tôi. Anh ấy đang ở Trung Quốc."),
        ("노민:", "중국에서 무엇을 합니까?", "Anh ấy làm gì ở Trung Quốc?"),
        ("사토루:", "대사관에서 일합니다.", "Anh ấy làm việc ở đại sứ quán.")
    ]

    for i, (speaker, kr_txt, vi_txt) in enumerate(dialogue):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.line_spacing = 1.3
        p.space_after = Pt(18)

        add_styled_run(p, f"{speaker}  ", Pt(21), color=COLOR_ACCENT_1, bold=True, is_korean=True)
        add_styled_run(p, kr_txt, Pt(22), color=COLOR_PRIMARY_TEXT, bold=True, is_korean=True)
        add_styled_run(p, f"\n              ({vi_txt})", Pt(18), color=COLOR_PRIMARY_TEXT, italic=True)


def build_slide_07(prs):
    """Slide 7: Ngữ pháp 1 – Trợ từ tân ngữ 을/를 (Trang 97)"""
    slide = create_content_slide_base(prs, "6. Ngữ pháp 1: Danh từ + 을/를")

    box = slide.shapes.add_textbox(MARGIN_LEFT, Inches(1.45), CONTENT_WIDTH, Inches(5.4))
    tf = box.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0

    p1 = tf.paragraphs[0]
    p1.line_spacing = 1.3
    p1.space_after = Pt(14)
    add_styled_run(p1, "•  Gắn vào sau danh từ chỉ ", Pt(20), color=COLOR_PRIMARY_TEXT)
    add_styled_run(p1, "đồ vật / sự việc bị tác động", Pt(20), color=COLOR_ACCENT_1, bold=True)
    add_styled_run(p1, " bởi hành động (trả lời cho câu hỏi: ", Pt(20), color=COLOR_PRIMARY_TEXT)
    add_styled_run(p1, "ăn cái gì, đọc cái gì, xem cái gì?", Pt(20), color=COLOR_PRIMARY_TEXT, italic=True)
    add_styled_run(p1, ").", Pt(20), color=COLOR_PRIMARY_TEXT)

    p_hd1 = tf.add_paragraph()
    p_hd1.space_after = Pt(8)
    add_styled_run(p_hd1, "Quy tắc gắn:", Pt(21), color=COLOR_ACCENT_1, bold=True)

    p_r1 = tf.add_paragraph()
    p_r1.line_spacing = 1.3
    p_r1.space_after = Pt(6)
    add_styled_run(p_r1, "•  Danh từ ", Pt(20), color=COLOR_PRIMARY_TEXT)
    add_styled_run(p_r1, "CÓ", Pt(20), color=COLOR_ACCENT_2, bold=True)
    add_styled_run(p_r1, " batchim  →  gắn ", Pt(20), color=COLOR_PRIMARY_TEXT)
    add_styled_run(p_r1, "을", Pt(22), color=COLOR_ACCENT_1, bold=True, is_korean=True)
    add_styled_run(p_r1, "   (", Pt(20), color=COLOR_PRIMARY_TEXT)
    add_styled_run(p_r1, "밥", Pt(21), color=COLOR_ACCENT_1, is_korean=True)
    add_styled_run(p_r1, " → ", Pt(20), color=COLOR_COVER_ACCENT, bold=True)
    add_styled_run(p_r1, "밥을", Pt(22), color=COLOR_ACCENT_1, bold=True, is_korean=True)
    add_styled_run(p_r1, ")", Pt(20), color=COLOR_PRIMARY_TEXT)

    p_r2 = tf.add_paragraph()
    p_r2.line_spacing = 1.3
    p_r2.space_after = Pt(22)
    add_styled_run(p_r2, "•  Danh từ ", Pt(20), color=COLOR_PRIMARY_TEXT)
    add_styled_run(p_r2, "KHÔNG", Pt(20), color=COLOR_ACCENT_2, bold=True)
    add_styled_run(p_r2, " batchim  →  gắn ", Pt(20), color=COLOR_PRIMARY_TEXT)
    add_styled_run(p_r2, "를", Pt(22), color=COLOR_ACCENT_1, bold=True, is_korean=True)
    add_styled_run(p_r2, "   (", Pt(20), color=COLOR_PRIMARY_TEXT)
    add_styled_run(p_r2, "영화", Pt(21), color=COLOR_ACCENT_1, is_korean=True)
    add_styled_run(p_r2, " → ", Pt(20), color=COLOR_COVER_ACCENT, bold=True)
    add_styled_run(p_r2, "영화를", Pt(22), color=COLOR_ACCENT_1, bold=True, is_korean=True)
    add_styled_run(p_r2, ")", Pt(20), color=COLOR_PRIMARY_TEXT)

    p_hd2 = tf.add_paragraph()
    p_hd2.space_after = Pt(8)
    add_styled_run(p_hd2, "Ví dụ mẫu:", Pt(21), color=COLOR_ACCENT_1, bold=True)

    examples = [
        ("민수가 책을 읽습니다.", "Min-su đọc sách."),
        ("승희가 영화를 봅니다.", "Seung-hee xem phim."),
        ("저는 한국어를 공부합니다.", "Tôi học tiếng Hàn.")
    ]
    for kr_s, vi_s in examples:
        p_ex = tf.add_paragraph()
        p_ex.line_spacing = 1.3
        p_ex.space_after = Pt(8)
        add_styled_run(p_ex, f"•  {kr_s}  ", Pt(23), color=COLOR_ACCENT_1, bold=True, is_korean=True)
        add_styled_run(p_ex, f"({vi_s})", Pt(20), color=COLOR_PRIMARY_TEXT)


def build_slide_08(prs):
    """Slide 8: Trang bìa Buổi 11"""
    topics = [
        "Ngữ pháp 2: Trợ từ nơi chốn 에서 (Phân biệt 에 và 에서)",
        "Ngữ pháp 3: Từ để hỏi 누구 (Ai), 어디 (Ở đâu), 무엇 (Cái gì)",
        "Quy tắc phát âm: Ngữ điệu câu hỏi & câu trả lời",
        "Văn hóa: Cách gọi họ hàng bên nội – bên ngoại của người Hàn"
    ]
    note = "Ôn nhanh 5 phút từ vựng gia đình (đặc biệt kiểm tra cặp 형/오빠 và 누나/언니)."
    create_cover_slide(
        prs,
        "CHƯƠNG 4: 이분이 누구입니까? – BUỔI 11",
        "Trợ từ 에서, Từ để hỏi 누구/어디/무엇, Ngữ điệu & Họ hàng Hàn Quốc",
        topics,
        note
    )


def build_slide_09(prs):
    """Slide 9: Ngữ pháp 2 – Trợ từ nơi chốn 에서 (Trang 98)"""
    slide = create_content_slide_base(prs, "1. Ngữ pháp 2: Địa điểm + 에서")

    # Giải thích
    intro_box = slide.shapes.add_textbox(MARGIN_LEFT, Inches(1.42), CONTENT_WIDTH, Inches(0.6))
    tf_i = intro_box.text_frame
    tf_i.word_wrap = True
    tf_i.margin_left = tf_i.margin_top = 0
    p_i = tf_i.paragraphs[0]
    add_styled_run(p_i, "•  Cũng dịch là ", Pt(20), color=COLOR_PRIMARY_TEXT)
    add_styled_run(p_i, "\"ở / tại\"", Pt(20), color=COLOR_ACCENT_1, bold=True)
    add_styled_run(p_i, ", nhưng dùng khi ", Pt(20), color=COLOR_PRIMARY_TEXT)
    add_styled_run(p_i, "có một hành động diễn ra", Pt(20), color=COLOR_ACCENT_2, bold=True)
    add_styled_run(p_i, " tại địa điểm đó.", Pt(20), color=COLOR_PRIMARY_TEXT)

    # Bảng phân biệt 에 vs 에서
    table_shape = slide.shapes.add_table(3, 4, MARGIN_LEFT, Inches(2.1), CONTENT_WIDTH, Inches(2.9))
    table = table_shape.table
    table.columns[0].width = Inches(1.4)
    table.columns[1].width = Inches(2.5)
    table.columns[2].width = Inches(3.833)
    table.columns[3].width = Inches(4.0)

    headers = ["Trợ từ", "Ý nghĩa", "Dấu hiệu nhận biết", "Ví dụ"]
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

    # Row 1: 에
    r1_cells = [
        [("에", Pt(24), COLOR_ACCENT_1, True, True)],
        [("Ở tại (đứng yên)", Pt(18), COLOR_PRIMARY_TEXT, False, False)],
        [("Đi với ", Pt(18), COLOR_PRIMARY_TEXT, False, False), ("있다 / 없다 / 계시다", Pt(19), COLOR_ACCENT_1, True, True)],
        [("집에 있습니다.", Pt(19), COLOR_ACCENT_1, True, True), (" (Ở nhà)", Pt(18), COLOR_PRIMARY_TEXT, False, False)]
    ]
    # Row 2: 에서
    r2_cells = [
        [("에서", Pt(24), COLOR_ACCENT_2, True, True)],
        [("Ở tại (hành động)", Pt(18), COLOR_PRIMARY_TEXT, False, False)],
        [("Đi với ", Pt(18), COLOR_PRIMARY_TEXT, False, False), ("Động từ hành động", Pt(18), COLOR_ACCENT_2, True, False), (" (ăn, học, làm việc...)", Pt(17), COLOR_PRIMARY_TEXT, False, True)],
        [("식당에서 밥을 먹습니다.", Pt(19), COLOR_ACCENT_1, True, True), ("\n(Ăn cơm ở nhà hàng)", Pt(17), COLOR_PRIMARY_TEXT, False, False)]
    ]

    for r_idx, row_data in enumerate((r1_cells, r2_cells), start=1):
        for c_idx, runs in enumerate(row_data):
            cell = table.cell(r_idx, c_idx)
            cell.fill.solid()
            cell.fill.fore_color.rgb = COLOR_BG_CONTENT
            set_cell_border(cell, bottom=(COLOR_TABLE_BORDER, 12700))
            tf = cell.text_frame
            tf.word_wrap = True
            tf.vertical_anchor = MSO_ANCHOR.MIDDLE
            p = tf.paragraphs[0]
            p.alignment = PP_ALIGN.CENTER if c_idx == 0 else PP_ALIGN.LEFT
            for txt, sz, col, bld, is_kr in runs:
                add_styled_run(p, txt, sz, color=col, bold=bld, is_korean=is_kr)

    # Ví dụ luyện tập bên dưới bảng
    ex_box = slide.shapes.add_textbox(MARGIN_LEFT, Inches(5.2), CONTENT_WIDTH, Inches(1.6))
    tf_e = ex_box.text_frame
    tf_e.word_wrap = True
    tf_e.margin_left = tf_e.margin_top = 0

    p_eh = tf_e.paragraphs[0]
    p_eh.space_after = Pt(6)
    add_styled_run(p_eh, "Ví dụ luyện tập:", Pt(20), color=COLOR_ACCENT_1, bold=True)

    for kr_s, vi_s in [
        ("도서관에서 책을 읽습니다.", "Đọc sách ở thư viện."),
        ("체육관에서 운동을 합니다.", "Tập thể dục ở phòng tập.")
    ]:
        p_ex = tf_e.add_paragraph()
        p_ex.line_spacing = 1.3
        p_ex.space_after = Pt(4)
        add_styled_run(p_ex, f"•  {kr_s}  ", Pt(21), color=COLOR_ACCENT_1, bold=True, is_korean=True)
        add_styled_run(p_ex, f"({vi_s})", Pt(19), color=COLOR_PRIMARY_TEXT)


def build_slide_10(prs):
    """Slide 10: Ngữ pháp 3 – 3 Từ để hỏi 누구, 어디, 무엇 (Trang 99)"""
    slide = create_content_slide_base(prs, "2. Ngữ pháp 3: Từ để hỏi (누구, 어디, 무엇)")

    items = [
        ("누구", "Ai", "Hỏi về người", "이분은 누구입니까?", "Vị này là ai?"),
        ("어디", "Ở đâu", "Hỏi về nơi chốn", "여기는 어디입니까?", "Đây là đâu?"),
        ("무엇", "Cái gì", "Hỏi về đồ vật/việc", "저것은 무엇입니까?", "Kia là cái gì?")
    ]

    box = slide.shapes.add_textbox(MARGIN_LEFT, Inches(1.5), CONTENT_WIDTH, Inches(3.7))
    tf = box.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0

    for i, (q_kr, q_vi, q_note, ex_kr, ex_vi) in enumerate(items):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.line_spacing = 1.35
        p.space_after = Pt(18)

        add_styled_run(p, f"•  {q_kr} ", Pt(26), color=COLOR_ACCENT_1, bold=True, is_korean=True)
        add_styled_run(p, f"= {q_vi} ", Pt(21), color=COLOR_ACCENT_2, bold=True)
        add_styled_run(p, f"({q_note})  →  ", Pt(19), color=COLOR_PRIMARY_TEXT, italic=True)
        add_styled_run(p, f"{ex_kr} ", Pt(22), color=COLOR_ACCENT_1, bold=True, is_korean=True)
        add_styled_run(p, f"({ex_vi})", Pt(19), color=COLOR_PRIMARY_TEXT)

    warn_lines = [
        [
            ("Khi ", COLOR_PRIMARY_TEXT, False, False),
            ("누구", COLOR_ACCENT_1, True, True),
            (" làm chủ ngữ gắn trợ từ ", COLOR_PRIMARY_TEXT, False, False),
            ("가", COLOR_ACCENT_1, True, True),
            (", người Hàn viết gọn thành ", COLOR_PRIMARY_TEXT, False, False),
            ("누가", COLOR_ACCENT_2, True, True),
            ("!", COLOR_PRIMARY_TEXT, False, False)
        ],
        [
            ("Ví dụ:  ", COLOR_PRIMARY_TEXT, False, False),
            ("교실에 누가 있습니까?", COLOR_ACCENT_1, True, True),
            (" (Trong phòng học có ai vậy?)   /   ", COLOR_PRIMARY_TEXT, False, False),
            ("누가 책을 읽습니까?", COLOR_ACCENT_1, True, True),
            (" (Ai đọc sách vậy?)", COLOR_PRIMARY_TEXT, False, False)
        ]
    ]
    add_tip_box(slide, warn_lines, top=Inches(5.45), height=Inches(1.35), label="Lưu ý đặc biệt")


def build_slide_11(prs):
    """Slide 11: Luyện tập tổng hợp – Giới thiệu gia đình & bạn bè (Trang 101–102)"""
    slide = create_content_slide_base(
        prs,
        "Thực hành đặt câu giới thiệu",
        "Gọi 3–4 học viên tập giới thiệu 1 người thân trong gia đình mình theo 3 câu mẫu trên."
    )

    box = slide.shapes.add_textbox(MARGIN_LEFT, Inches(1.6), CONTENT_WIDTH, Inches(4.8))
    tf = box.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0

    p_hd = tf.paragraphs[0]
    p_hd.space_after = Pt(18)
    add_styled_run(p_hd, "Mẫu câu chuẩn (Lấy từ Bài tập 2 & 3):", Pt(21), color=COLOR_ACCENT_1, bold=True)

    # Câu 1
    p1 = tf.add_paragraph()
    p1.line_spacing = 1.35
    p1.space_after = Pt(20)
    add_styled_run(p1, "1.  이분은 제 어머니입니다.\n", Pt(26), color=COLOR_ACCENT_1, bold=True, is_korean=True)
    add_styled_run(p1, "     →  Vị này là mẹ tôi.", Pt(20), color=COLOR_PRIMARY_TEXT)

    # Câu 2
    p2 = tf.add_paragraph()
    p2.line_spacing = 1.35
    p2.space_after = Pt(20)
    add_styled_run(p2, "2.  어머니는 미국에 계십니다.\n", Pt(26), color=COLOR_ACCENT_1, bold=True, is_korean=True)
    add_styled_run(p2, "     →  Mẹ tôi đang ở Mỹ  ", Pt(20), color=COLOR_PRIMARY_TEXT)
    add_styled_run(p2, "(nhớ dùng kính ngữ ", Pt(19), color=COLOR_ACCENT_2, italic=True)
    add_styled_run(p2, "계십니다", Pt(20), color=COLOR_ACCENT_2, bold=True, is_korean=True)
    add_styled_run(p2, ").", Pt(19), color=COLOR_ACCENT_2, italic=True)

    # Câu 3
    p3 = tf.add_paragraph()
    p3.line_spacing = 1.35
    add_styled_run(p3, "3.  학교에서 학생을 가르치십니다.\n", Pt(26), color=COLOR_ACCENT_1, bold=True, is_korean=True)
    add_styled_run(p3, "     →  Mẹ dạy học sinh ở trường.", Pt(20), color=COLOR_PRIMARY_TEXT)


def build_slide_12(prs):
    """Slide 12: Quy tắc phát âm – Ngữ điệu câu hỏi & câu kể (Trang 103)"""
    slide = create_content_slide_base(prs, "3. Ngữ điệu lên giọng và xuống giọng")

    box = slide.shapes.add_textbox(MARGIN_LEFT, Inches(1.55), CONTENT_WIDTH, Inches(5.1))
    tf = box.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0

    # Quy tắc 1
    p1 = tf.paragraphs[0]
    p1.line_spacing = 1.35
    p1.space_after = Pt(8)
    add_styled_run(p1, "1. Lên giọng ở cuối câu (↗): ", Pt(22), color=COLOR_ACCENT_2, bold=True)
    add_styled_run(p1, "Dùng cho câu hỏi ", Pt(20), color=COLOR_PRIMARY_TEXT)
    add_styled_run(p1, "Có / Không", Pt(20), color=COLOR_ACCENT_1, bold=True)
    add_styled_run(p1, " (không có từ để hỏi).", Pt(20), color=COLOR_PRIMARY_TEXT)

    p1_ex = tf.add_paragraph()
    p1_ex.line_spacing = 1.35
    p1_ex.space_after = Pt(28)
    add_styled_run(p1_ex, "     •  체육관이 있습니까? ", Pt(24), color=COLOR_ACCENT_1, bold=True, is_korean=True)
    add_styled_run(p1_ex, "(↗)     /     ", Pt(22), color=COLOR_ACCENT_2, bold=True)
    add_styled_run(p1_ex, "외국인입니까? ", Pt(24), color=COLOR_ACCENT_1, bold=True, is_korean=True)
    add_styled_run(p1_ex, "(↗)", Pt(22), color=COLOR_ACCENT_2, bold=True)

    # Quy tắc 2
    p2 = tf.add_paragraph()
    p2.line_spacing = 1.35
    p2.space_after = Pt(8)
    add_styled_run(p2, "2. Xuống giọng ở cuối câu (↘): ", Pt(22), color=COLOR_ACCENT_1, bold=True)
    add_styled_run(p2, "Dùng cho câu hỏi ", Pt(20), color=COLOR_PRIMARY_TEXT)
    add_styled_run(p2, "có từ để hỏi", Pt(20), color=COLOR_ACCENT_1, bold=True)
    add_styled_run(p2, " (", Pt(20), color=COLOR_PRIMARY_TEXT)
    add_styled_run(p2, "누구, 어디, 무엇", Pt(21), color=COLOR_ACCENT_1, bold=True, is_korean=True)
    add_styled_run(p2, "), câu trả lời, câu kể và câu mời.", Pt(20), color=COLOR_PRIMARY_TEXT)

    p2_ex1 = tf.add_paragraph()
    p2_ex1.line_spacing = 1.35
    p2_ex1.space_after = Pt(8)
    add_styled_run(p2_ex1, "     •  어디에 가십니까? ", Pt(24), color=COLOR_ACCENT_1, bold=True, is_korean=True)
    add_styled_run(p2_ex1, "(↘)     /     ", Pt(22), color=COLOR_ACCENT_1, bold=True)
    add_styled_run(p2_ex1, "이것이 무엇입니까? ", Pt(24), color=COLOR_ACCENT_1, bold=True, is_korean=True)
    add_styled_run(p2_ex1, "(↘)", Pt(22), color=COLOR_ACCENT_1, bold=True)

    p2_ex2 = tf.add_paragraph()
    p2_ex2.line_spacing = 1.35
    add_styled_run(p2_ex2, "     •  네, 체육관이 있습니다. ", Pt(24), color=COLOR_ACCENT_1, bold=True, is_korean=True)
    add_styled_run(p2_ex2, "(↘)", Pt(22), color=COLOR_ACCENT_1, bold=True)


def build_slide_13(prs):
    """Slide 13: Tìm hiểu văn hóa – Quan hệ họ hàng Hàn Quốc (Trang 104)"""
    slide = create_content_slide_base(prs, "4. Cách gọi họ hàng bên Nội & bên Ngoại")

    table_shape = slide.shapes.add_table(4, 3, MARGIN_LEFT, Inches(1.45), CONTENT_WIDTH, Inches(4.15))
    table = table_shape.table
    table.columns[0].width = Inches(2.9)
    table.columns[1].width = Inches(5.3)
    table.columns[2].width = Inches(3.533)

    headers = ["Quan hệ", "Bên Nội (Cha)", "Bên Ngoại (Mẹ)"]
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
        ("Ông / Bà",
         [("할아버지", True), (" / ", False), ("할머니", True)],
         [("외할아버지", True), (" / ", False), ("외할머니", True)]),
        ("Bác trai / Chú / Cậu",
         [("큰아버지", True), (" (bác có vợ)\n", False), ("작은아버지", True), (" (chú có vợ)\n", False), ("삼촌", True), (" (chú/bác chưa vợ)", False)],
         [("외삼촌", True), (" (cậu)", False)]),
        ("Cô / Dì",
         [("고모", True), (" (cô)", False)],
         [("이모", True), (" (dì)", False)])
    ]

    for r_idx, (rel, noi_parts, ngoai_parts) in enumerate(rows_data, start=1):
        for c_idx in range(3):
            cell = table.cell(r_idx, c_idx)
            cell.fill.solid()
            cell.fill.fore_color.rgb = COLOR_BG_CONTENT
            set_cell_border(cell, bottom=(COLOR_TABLE_BORDER, 12700))
            tf = cell.text_frame
            tf.word_wrap = True
            tf.vertical_anchor = MSO_ANCHOR.MIDDLE
            p = tf.paragraphs[0]
            p.line_spacing = 1.25
            p.alignment = PP_ALIGN.CENTER if c_idx == 0 else PP_ALIGN.LEFT

            if c_idx == 0:
                add_styled_run(p, rel, Pt(19), color=COLOR_PRIMARY_TEXT, bold=True)
            else:
                parts = noi_parts if c_idx == 1 else ngoai_parts
                for txt, is_kr in parts:
                    add_styled_run(
                        p,
                        txt,
                        Pt(20 if is_kr else 18),
                        color=COLOR_ACCENT_1 if is_kr else COLOR_PRIMARY_TEXT,
                        bold=is_kr,
                        is_korean=is_kr
                    )

    tip_lines = [[
        ("Họ hàng bên ngoại thường có thêm chữ ", COLOR_PRIMARY_TEXT, False, False),
        ("외", COLOR_ACCENT_2, True, True),
        (" (", COLOR_PRIMARY_TEXT, False, False),
        ("외할아버지, 외할머니, 외삼촌", COLOR_ACCENT_1, True, True),
        ("), riêng dì gọi là ", COLOR_PRIMARY_TEXT, False, False),
        ("이모", COLOR_ACCENT_2, True, True),
        (".", COLOR_PRIMARY_TEXT, False, False)
    ]]
    add_tip_box(slide, tip_lines, top=Inches(5.9), height=Inches(0.95), label="Mẹo nhớ")


def build_slide_14(prs):
    """Slide 14: Tổng kết Chương 4 & Bài tập trên Website"""
    slide = create_content_slide_base(prs, "Tổng kết Chương 4 – Luyện tập tại nhà")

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
    add_styled_run(p1, "•  Từ vựng gia đình (", Pt(20), color=COLOR_PRIMARY_TEXT)
    add_styled_run(p1, "형/오빠, 누나/언니", Pt(20), color=COLOR_ACCENT_1, bold=True, is_korean=True)
    add_styled_run(p1, "), họ hàng nội/ngoại và động từ thường dùng.", Pt(20), color=COLOR_PRIMARY_TEXT)

    p2 = tf.add_paragraph()
    p2.line_spacing = 1.3
    p2.space_after = Pt(8)
    add_styled_run(p2, "•  Trợ từ tân ngữ ", Pt(20), color=COLOR_PRIMARY_TEXT)
    add_styled_run(p2, "을/를", Pt(21), color=COLOR_ACCENT_1, bold=True, is_korean=True)
    add_styled_run(p2, ", phân biệt ", Pt(20), color=COLOR_PRIMARY_TEXT)
    add_styled_run(p2, "에", Pt(21), color=COLOR_ACCENT_1, bold=True, is_korean=True)
    add_styled_run(p2, " (tồn tại) vs ", Pt(20), color=COLOR_PRIMARY_TEXT)
    add_styled_run(p2, "에서", Pt(21), color=COLOR_ACCENT_2, bold=True, is_korean=True)
    add_styled_run(p2, " (hành động diễn ra).", Pt(20), color=COLOR_PRIMARY_TEXT)

    p3 = tf.add_paragraph()
    p3.line_spacing = 1.3
    p3.space_after = Pt(24)
    add_styled_run(p3, "•  Từ để hỏi ", Pt(20), color=COLOR_PRIMARY_TEXT)
    add_styled_run(p3, "누구 (누가), 어디, 무엇", Pt(21), color=COLOR_ACCENT_1, bold=True, is_korean=True)
    add_styled_run(p3, " và ngữ điệu lên/xuống giọng.", Pt(20), color=COLOR_PRIMARY_TEXT)

    p_hd2 = tf.add_paragraph()
    p_hd2.space_after = Pt(10)
    add_styled_run(p_hd2, "Nhiệm vụ về nhà:", Pt(22), color=COLOR_ACCENT_2, bold=True)

    p_hw1 = tf.add_paragraph()
    p_hw1.line_spacing = 1.3
    p_hw1.space_after = Pt(8)
    add_styled_run(p_hw1, "1.  Hoàn thành phần ", Pt(20), color=COLOR_PRIMARY_TEXT)
    add_styled_run(p_hw1, "Tự học", Pt(20), color=COLOR_ACCENT_1, bold=True, italic=True)
    add_styled_run(p_hw1, " trong giáo trình (Trang 105).", Pt(20), color=COLOR_PRIMARY_TEXT)

    p_hw2 = tf.add_paragraph()
    p_hw2.line_spacing = 1.3
    add_styled_run(p_hw2, "2.  Quét mã QR vào Website luyện Flashcard Gia đình – Động từ & làm trắc nghiệm Chương 4.", Pt(20), color=COLOR_PRIMARY_TEXT)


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

    print(f"Bắt đầu khởi tạo {len(slide_builders)} slide Chương 4...")
    for idx, builder in enumerate(slide_builders, start=1):
        builder(prs)
        print(f" - Đã tạo Slide {idx}")

    apply_global_font_rules(prs)

    output_dir = "output_pptx"
    os.makedirs(output_dir, exist_ok=True)
    output_path = os.path.join(output_dir, "Bai_04_Chapter4.pptx")

    prs.save(output_path)
    print(f"\nXuất file thành công! Đường dẫn: {output_path}")
    print(f"Tổng số slide: {len(prs.slides)}")


if __name__ == "__main__":
    main()
