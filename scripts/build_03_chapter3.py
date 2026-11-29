"""
Script tạo file PowerPoint Bai_03_Chapter3.pptx từ slides_md/slide_03_chapter3.md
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
    set_p_text(p_tag, "GIÁO TRÌNH TIẾNG HÀN THỰC HÀNH 1 (TRANG 82 – 93)", font_size=Pt(16), bold=True, color=COLOR_COVER_ACCENT)

    # Tiêu đề chính
    title_box = slide.shapes.add_textbox(MARGIN_LEFT, Inches(2.05), CONTENT_WIDTH, Inches(1.15))
    tf_title = title_box.text_frame
    tf_title.word_wrap = True
    p_title = tf_title.paragraphs[0]
    set_p_text(p_title, title_text, font_size=Pt(34), bold=True, color=COLOR_COVER_TEXT)

    # Tiêu đề phụ buổi học
    sub_box = slide.shapes.add_textbox(MARGIN_LEFT, Inches(3.25), CONTENT_WIDTH, Inches(0.6))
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
    """Slide 1: Trang bìa Buổi 8"""
    topics = [
        "Từ vựng: Địa điểm trường học, Từ chỉ thị, Vị trí & Tính từ",
        "Hội thoại hỏi đường trong trường học",
        "Ngữ pháp 1: Trợ từ chủ ngữ 이/가 & Liên từ 와/과"
    ]
    note = "Ôn nhanh 3 phút cách dùng 은/는 và kính ngữ -(으)시- trước khi vào bài mới."
    create_cover_slide(
        prs,
        "CHƯƠNG 3: 도서관이 저기에 있습니다 (THƯ VIỆN Ở ĐẰNG KIA) – BUỔI 8",
        "Từ vựng Trường học – Vị trí – Tính từ, Đàm thoại & Trợ từ 이/가",
        topics,
        note
    )


def build_slide_02(prs):
    """Slide 2: Từ vựng 1 – Địa điểm trong trường học (Trang 83)"""
    slide = create_content_slide_base(prs, "1. Các khu vực trong trường học (학교)")

    col1 = [
        ("학교", "Trường học"),
        ("도서관", "Thư viện"),
        ("교실", "Phòng học"),
        ("강당", "Giảng đường / Hội trường")
    ]
    col2 = [
        ("운동장", "Sân chơi / Sân vận động"),
        ("체육관", "Phòng tập thể dục / Nhà thi đấu"),
        ("학생 식당", "Quán ăn sinh viên / Căng-tin"),
        ("기숙사", "Ký túc xá")
    ]

    for c_idx, c_list in enumerate((col1, col2)):
        left_x = MARGIN_LEFT + c_idx * Inches(6.05)
        box = slide.shapes.add_textbox(left_x, Inches(1.65), Inches(5.68), Inches(4.8))
        tf = box.text_frame
        tf.word_wrap = True
        tf.margin_left = tf.margin_top = 0

        for i, (kr, vi) in enumerate(c_list):
            p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
            p.line_spacing = 1.3
            p.space_after = Pt(24)
            add_styled_run(p, f"•  {kr}\n", Pt(28), color=COLOR_ACCENT_1, bold=True, is_korean=True)
            add_styled_run(p, f"    ({vi})", Pt(20), color=COLOR_PRIMARY_TEXT)

    # Đường kẻ dọc mảnh chia 2 cột
    v_line = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE,
        MARGIN_LEFT + Inches(5.78), Inches(1.65), Inches(0.015), Inches(4.8)
    )
    v_line.fill.solid()
    v_line.fill.fore_color.rgb = COLOR_LINE
    v_line.line.fill.background()


def build_slide_03(prs):
    """Slide 3: Từ vựng 2 – Từ chỉ thị Nơi chốn & Đồ vật (Trang 83)"""
    slide = create_content_slide_base(
        prs,
        "2. Từ chỉ thị (여기/거기/저기 & 이것/그것/저것)",
        "Chỉ trực tiếp vào đồ vật trên bàn giáo viên (이것), đồ vật trên bàn học viên (그것) và vật ở cuối lớp (저것) để học sinh phân biệt ngay."
    )

    table_shape = slide.shapes.add_table(5, 3, MARGIN_LEFT, Inches(1.55), CONTENT_WIDTH, Inches(4.8))
    table = table_shape.table
    table.columns[0].width = Inches(3.5)
    table.columns[1].width = Inches(4.116)
    table.columns[2].width = Inches(4.117)

    headers = [
        ("Khoảng cách", ""),
        ("Chỉ Nơi chốn ", "(장소)"),
        ("Chỉ Đồ vật ", "(사물)")
    ]

    rows_data = [
        ("Gần người nói", ("여기", " (Ở đây)"), ("이것", " (Cái này)")),
        ("Gần người nghe", ("거기", " (Đằng đó)"), ("그것", " (Cái đó)")),
        ("Xa cả 2 người", ("저기", " (Đằng kia)"), ("저것", " (Cái kia)")),
        ("Từ để hỏi", ("어디", " (Ở đâu)"), ("무엇", " (Cái gì)"))
    ]

    # Header
    for c_idx, (h_vi, h_kr) in enumerate(headers):
        cell = table.cell(0, c_idx)
        cell.fill.solid()
        cell.fill.fore_color.rgb = COLOR_TABLE_HEADER_BG
        set_cell_border(cell, top=(COLOR_TABLE_BORDER, 12700), bottom=(COLOR_TABLE_BORDER, 12700))
        tf = cell.text_frame
        tf.word_wrap = True
        tf.vertical_anchor = MSO_ANCHOR.MIDDLE
        p = tf.paragraphs[0]
        p.alignment = PP_ALIGN.CENTER
        add_styled_run(p, h_vi, Pt(19), color=COLOR_PRIMARY_TEXT, bold=True, is_korean=False)
        if h_kr:
            add_styled_run(p, h_kr, Pt(19), color=COLOR_ACCENT_1, bold=True, is_korean=True)

    # Rows
    for r_idx, (dist, (place_kr, place_vi), (thing_kr, thing_vi)) in enumerate(rows_data, start=1):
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
                add_styled_run(p, dist, Pt(19), color=COLOR_ACCENT_2 if r_idx == 4 else COLOR_PRIMARY_TEXT, bold=True, is_korean=False)
            elif c_idx == 1:
                add_styled_run(p, place_kr, Pt(24), color=COLOR_ACCENT_1, bold=True, is_korean=True)
                add_styled_run(p, place_vi, Pt(19), color=COLOR_PRIMARY_TEXT, is_korean=False)
            else:
                add_styled_run(p, thing_kr, Pt(24), color=COLOR_ACCENT_1, bold=True, is_korean=True)
                add_styled_run(p, thing_vi, Pt(19), color=COLOR_PRIMARY_TEXT, is_korean=False)


def build_slide_04(prs):
    """Slide 4: Từ vựng 3 – Từ chỉ vị trí (위치) (Trang 83)"""
    slide = create_content_slide_base(prs, "3. Từ chỉ vị trí (위치)")

    pairs = [
        ("위", "Trên", "아래", "Dưới"),
        ("앞", "Trước", "뒤", "Sau"),
        ("오른쪽", "Bên phải", "왼쪽", "Bên trái"),
        ("안", "Bên trong", "밖", "Bên ngoài")
    ]

    box = slide.shapes.add_textbox(MARGIN_LEFT, Inches(1.48), CONTENT_WIDTH, Inches(4.2))
    tf = box.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0

    for i, (k1, v1, k2, v2) in enumerate(pairs):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.line_spacing = 1.3
        p.space_after = Pt(14)

        add_styled_run(p, f"•  {k1} ", Pt(26), color=COLOR_ACCENT_1, bold=True, is_korean=True)
        add_styled_run(p, f"({v1})   ", Pt(20), color=COLOR_PRIMARY_TEXT)
        add_styled_run(p, "↔   ", Pt(22), color=COLOR_COVER_ACCENT, bold=True)
        add_styled_run(p, f"{k2} ", Pt(26), color=COLOR_ACCENT_1, bold=True, is_korean=True)
        add_styled_run(p, f"({v2})", Pt(20), color=COLOR_PRIMARY_TEXT)

    p_extra = tf.add_paragraph()
    p_extra.line_spacing = 1.3
    add_styled_run(p_extra, "•  옆 ", Pt(26), color=COLOR_ACCENT_1, bold=True, is_korean=True)
    add_styled_run(p_extra, "(Bên cạnh)     |     ", Pt(20), color=COLOR_PRIMARY_TEXT)
    add_styled_run(p_extra, "사이 ", Pt(26), color=COLOR_ACCENT_1, bold=True, is_korean=True)
    add_styled_run(p_extra, "(Ở giữa)", Pt(20), color=COLOR_PRIMARY_TEXT)

    tip_lines = [[
        ("Đồ vật + Vị trí + ", COLOR_PRIMARY_TEXT, False, False),
        ("에", COLOR_ACCENT_2, True, True),
        ("   (Ví dụ: ", COLOR_PRIMARY_TEXT, False, False),
        ("책상 위에", COLOR_ACCENT_1, True, True),
        (" = ở trên bàn học).", COLOR_PRIMARY_TEXT, False, False)
    ]]
    add_tip_box(slide, tip_lines, top=Inches(5.9), height=Inches(0.95), label="Mẹo ghép cụm vị trí")


def build_slide_05(prs):
    """Slide 5: Từ vựng 4 – 6 Cặp Tính từ trái nghĩa & Từ bổ trợ (Trang 83–93)"""
    slide = create_content_slide_base(prs, "4. Tính từ miêu tả & Từ vựng trong bài")

    # Cột trái: 6 cặp tính từ trái nghĩa
    l_hd = slide.shapes.add_textbox(MARGIN_LEFT, Inches(1.42), Inches(5.4), Inches(0.45))
    tf_lh = l_hd.text_frame
    tf_lh.word_wrap = True
    tf_lh.margin_left = tf_lh.margin_top = 0
    set_p_text(tf_lh.paragraphs[0], "•  6 Cặp tính từ trái nghĩa:", font_size=Pt(20), bold=True, color=COLOR_ACCENT_1)

    adj_pairs = [
        ("크다", "Lớn, to", "작다", "Nhỏ"),
        ("많다", "Nhiều", "적다", "Ít"),
        ("높다", "Cao", "낮다", "Thấp"),
        ("길다", "Dài", "짧다", "Ngắn"),
        ("넓다", "Rộng", "좁다", "Hẹp"),
        ("있다", "Có", "없다", "Không có")
    ]

    l_box = slide.shapes.add_textbox(MARGIN_LEFT, Inches(1.95), Inches(5.45), Inches(4.8))
    tf_l = l_box.text_frame
    tf_l.word_wrap = True
    tf_l.margin_left = tf_l.margin_top = 0

    for i, (k1, v1, k2, v2) in enumerate(adj_pairs):
        p = tf_l.paragraphs[0] if i == 0 else tf_l.add_paragraph()
        p.line_spacing = 1.3
        p.space_after = Pt(14)
        add_styled_run(p, f"{k1} ", Pt(22), color=COLOR_ACCENT_1, bold=True, is_korean=True)
        add_styled_run(p, f"({v1}) ", Pt(18), color=COLOR_PRIMARY_TEXT)
        add_styled_run(p, "↔ ", Pt(19), color=COLOR_COVER_ACCENT, bold=True)
        add_styled_run(p, f"{k2} ", Pt(22), color=COLOR_ACCENT_1, bold=True, is_korean=True)
        add_styled_run(p, f"({v2})", Pt(18), color=COLOR_PRIMARY_TEXT)

    # Đường kẻ dọc mảnh chia 2 cột
    v_line = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE,
        MARGIN_LEFT + Inches(5.55), Inches(1.45), Inches(0.015), Inches(5.3)
    )
    v_line.fill.solid()
    v_line.fill.fore_color.rgb = COLOR_LINE
    v_line.line.fill.background()

    # Cột phải: Đồ vật & Hành động gặp trong bài tập
    r_left = MARGIN_LEFT + Inches(5.8)
    r_box = slide.shapes.add_textbox(r_left, Inches(1.42), Inches(5.93), Inches(5.4))
    tf_r = r_box.text_frame
    tf_r.word_wrap = True
    tf_r.margin_left = tf_r.margin_top = 0

    p_rh1 = tf_r.paragraphs[0]
    p_rh1.space_after = Pt(6)
    add_styled_run(p_rh1, "•  Đồ vật gặp trong bài tập:", Pt(20), color=COLOR_ACCENT_2, bold=True)

    objects = [
        ("연필", "bút chì"), ("시계", "đồng hồ"), ("침대", "giường"),
        ("컴퓨터", "máy tính"), ("텔레비전", "tivi"), ("탁자", "bàn trà"),
        ("바지", "quần"), ("양말", "tất/vớ"), ("모자", "nón"),
        ("신발", "giày dép"), ("고양이", "con mèo"), ("사과", "quả táo")
    ]
    p_obj = tf_r.add_paragraph()
    p_obj.line_spacing = 1.35
    p_obj.space_after = Pt(16)
    for i, (kr, vi) in enumerate(objects):
        add_styled_run(p_obj, f"{kr} ", Pt(19), color=COLOR_ACCENT_1, bold=True, is_korean=True)
        add_styled_run(p_obj, f"({vi})", Pt(18), color=COLOR_PRIMARY_TEXT)
        if i < len(objects) - 1:
            add_styled_run(p_obj, ",  ", Pt(18), color=COLOR_PRIMARY_TEXT)

    p_rh2 = tf_r.add_paragraph()
    p_rh2.space_after = Pt(6)
    add_styled_run(p_rh2, "•  Địa điểm & Hành động:", Pt(20), color=COLOR_ACCENT_2, bold=True)

    actions = [
        ("서점", "nhà sách"), ("식당", "nhà hàng"), ("거실", "phòng khách"),
        ("수영하다", "bơi"), ("산책하다", "đi dạo"),
        ("이야기하다", "nói chuyện"), ("살다", "sống")
    ]
    p_act = tf_r.add_paragraph()
    p_act.line_spacing = 1.35
    for i, (kr, vi) in enumerate(actions):
        add_styled_run(p_act, f"{kr} ", Pt(19), color=COLOR_ACCENT_1, bold=True, is_korean=True)
        add_styled_run(p_act, f"({vi})", Pt(18), color=COLOR_PRIMARY_TEXT)
        if i < len(actions) - 1:
            add_styled_run(p_act, ",  ", Pt(18), color=COLOR_PRIMARY_TEXT)


def build_slide_06(prs):
    """Slide 6: Đàm thoại mẫu – Xem bản đồ trường học (Trang 84)"""
    slide = create_content_slide_base(prs, "5. Đàm thoại: Hỏi đường & Rủ nhau cùng đi")

    # 1 khối nền màu nhạt (không viền) cho đoạn hội thoại
    dlg_box = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE,
        MARGIN_LEFT, Inches(1.45), CONTENT_WIDTH, Inches(3.85)
    )
    dlg_box.fill.solid()
    dlg_box.fill.fore_color.rgb = COLOR_MINT_BG
    dlg_box.line.fill.background()

    tf = dlg_box.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    tf.margin_left = Inches(0.35)
    tf.margin_right = Inches(0.35)
    tf.margin_top = Inches(0.15)
    tf.margin_bottom = Inches(0.15)

    dialogue = [
        ("메이:", [("민수 씨, 이것이 무엇입니까?", False)], "Min-su, đây là gì vậy?"),
        ("민수:", [("이것은 학교 안내 지도입니다.", False)], "Đây là sơ đồ hướng dẫn của trường."),
        ("메이:", [("학교가 큽니다. 도서관", False), ("과", True), (" 체육관이 어디에 있습니까?", False)], "Trường lớn thật. Thư viện và phòng tập thể dục ở đâu?"),
        ("민수:", [("여기에 있습니다. 같이 갑시다.", False)], "Ở đây nè. Chúng ta cùng đi thôi.")
    ]

    for i, (speaker, kr_parts, vi) in enumerate(dialogue):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.line_spacing = 1.25
        p.space_after = Pt(10)

        add_styled_run(p, f"{speaker}  ", Pt(20), color=COLOR_ACCENT_1, bold=True, is_korean=True)
        for txt, hl in kr_parts:
            col = COLOR_ACCENT_2 if hl else COLOR_PRIMARY_TEXT
            add_styled_run(p, txt, Pt(21), color=col, bold=True, is_korean=True)
        add_styled_run(p, f"\n          ({vi})", Pt(18), color=COLOR_PRIMARY_TEXT, italic=True)

    # Mẹo nối 2 danh từ (와 / 과) đặt trực tiếp trên nền slide (tránh dùng thêm hộp thứ 2)
    tip_box = slide.shapes.add_textbox(MARGIN_LEFT, Inches(5.45), CONTENT_WIDTH, Inches(1.45))
    tf_t = tip_box.text_frame
    tf_t.word_wrap = True
    tf_t.margin_left = tf_t.margin_top = 0

    p_th = tf_t.paragraphs[0]
    p_th.space_after = Pt(6)
    add_styled_run(p_th, "★ Mẹo nối 2 danh từ (", Pt(19), color=COLOR_ACCENT_2, bold=True)
    add_styled_run(p_th, "와 / 과", Pt(20), color=COLOR_ACCENT_1, bold=True, is_korean=True)
    add_styled_run(p_th, " = và, với):", Pt(19), color=COLOR_ACCENT_2, bold=True)

    p_t1 = tf_t.add_paragraph()
    p_t1.line_spacing = 1.25
    p_t1.space_after = Pt(4)
    add_styled_run(p_t1, "   •  Danh từ KHÔNG batchim  →  dùng ", Pt(19), color=COLOR_PRIMARY_TEXT)
    add_styled_run(p_t1, "와", Pt(20), color=COLOR_ACCENT_1, bold=True, is_korean=True)
    add_styled_run(p_t1, "  (", Pt(19), color=COLOR_PRIMARY_TEXT)
    add_styled_run(p_t1, "프랑스와 한국", Pt(19), color=COLOR_ACCENT_1, bold=True, is_korean=True)
    add_styled_run(p_t1, " – Pháp và Hàn Quốc)", Pt(19), color=COLOR_PRIMARY_TEXT)

    p_t2 = tf_t.add_paragraph()
    p_t2.line_spacing = 1.25
    add_styled_run(p_t2, "   •  Danh từ CÓ batchim  →  dùng ", Pt(19), color=COLOR_PRIMARY_TEXT)
    add_styled_run(p_t2, "과", Pt(20), color=COLOR_ACCENT_1, bold=True, is_korean=True)
    add_styled_run(p_t2, "  (", Pt(19), color=COLOR_PRIMARY_TEXT)
    add_styled_run(p_t2, "도서관과 체육관", Pt(19), color=COLOR_ACCENT_1, bold=True, is_korean=True)
    add_styled_run(p_t2, " – Thư viện và phòng tập)", Pt(19), color=COLOR_PRIMARY_TEXT)


def build_slide_07(prs):
    """Slide 7: Ngữ pháp 1 – Trợ từ chủ ngữ 이/가 (Trang 85)"""
    slide = create_content_slide_base(prs, "6. Ngữ pháp 1: Danh từ + 이/가")

    box = slide.shapes.add_textbox(MARGIN_LEFT, Inches(1.45), CONTENT_WIDTH, Inches(5.4))
    tf = box.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0

    p1 = tf.paragraphs[0]
    p1.line_spacing = 1.3
    p1.space_after = Pt(14)
    add_styled_run(p1, "•  Gắn sau danh từ để đánh dấu ", Pt(20), color=COLOR_PRIMARY_TEXT)
    add_styled_run(p1, "ai / cái gì", Pt(20), color=COLOR_ACCENT_1, bold=True)
    add_styled_run(p1, " là chủ ngữ của câu.", Pt(20), color=COLOR_PRIMARY_TEXT)

    p_hd1 = tf.add_paragraph()
    p_hd1.space_after = Pt(8)
    add_styled_run(p_hd1, "Quy tắc gắn:", Pt(21), color=COLOR_ACCENT_1, bold=True)

    p_r1 = tf.add_paragraph()
    p_r1.line_spacing = 1.3
    p_r1.space_after = Pt(6)
    add_styled_run(p_r1, "•  Danh từ ", Pt(20), color=COLOR_PRIMARY_TEXT)
    add_styled_run(p_r1, "CÓ", Pt(20), color=COLOR_ACCENT_2, bold=True)
    add_styled_run(p_r1, " batchim  →  gắn ", Pt(20), color=COLOR_PRIMARY_TEXT)
    add_styled_run(p_r1, "이", Pt(22), color=COLOR_ACCENT_1, bold=True, is_korean=True)
    add_styled_run(p_r1, "   (", Pt(20), color=COLOR_PRIMARY_TEXT)
    add_styled_run(p_r1, "학생", Pt(21), color=COLOR_ACCENT_1, is_korean=True)
    add_styled_run(p_r1, " → ", Pt(20), color=COLOR_COVER_ACCENT, bold=True)
    add_styled_run(p_r1, "학생이", Pt(22), color=COLOR_ACCENT_1, bold=True, is_korean=True)
    add_styled_run(p_r1, ")", Pt(20), color=COLOR_PRIMARY_TEXT)

    p_r2 = tf.add_paragraph()
    p_r2.line_spacing = 1.3
    p_r2.space_after = Pt(22)
    add_styled_run(p_r2, "•  Danh từ ", Pt(20), color=COLOR_PRIMARY_TEXT)
    add_styled_run(p_r2, "KHÔNG", Pt(20), color=COLOR_ACCENT_2, bold=True)
    add_styled_run(p_r2, " batchim  →  gắn ", Pt(20), color=COLOR_PRIMARY_TEXT)
    add_styled_run(p_r2, "가", Pt(22), color=COLOR_ACCENT_1, bold=True, is_korean=True)
    add_styled_run(p_r2, "   (", Pt(20), color=COLOR_PRIMARY_TEXT)
    add_styled_run(p_r2, "친구", Pt(21), color=COLOR_ACCENT_1, is_korean=True)
    add_styled_run(p_r2, " → ", Pt(20), color=COLOR_COVER_ACCENT, bold=True)
    add_styled_run(p_r2, "친구가", Pt(22), color=COLOR_ACCENT_1, bold=True, is_korean=True)
    add_styled_run(p_r2, ")", Pt(20), color=COLOR_PRIMARY_TEXT)

    p_hd2 = tf.add_paragraph()
    p_hd2.space_after = Pt(8)
    add_styled_run(p_hd2, "Ví dụ mẫu:", Pt(21), color=COLOR_ACCENT_1, bold=True)

    examples = [
        ("운동장이 넓습니다.", "Sân vận động rộng."),
        ("기숙사가 높습니다.", "Ký túc xá cao."),
        ("마이클이 운동합니다.", "Michael tập thể dục.")
    ]
    for kr_s, vi_s in examples:
        p_ex = tf.add_paragraph()
        p_ex.line_spacing = 1.3
        p_ex.space_after = Pt(8)
        add_styled_run(p_ex, f"•  {kr_s}  ", Pt(23), color=COLOR_ACCENT_1, bold=True, is_korean=True)
        add_styled_run(p_ex, f"({vi_s})", Pt(20), color=COLOR_PRIMARY_TEXT)


def build_slide_08(prs):
    """Slide 8: Trang bìa Buổi 9"""
    topics = [
        "Ngữ pháp 2: Địa điểm + 에 있다 / 없다",
        "Ngữ pháp 3: Câu rủ rê -(으)ㅂ시다",
        "Quy tắc phát âm: Đọc căng chữ ㄱ thành [ㄲ]",
        "Văn hóa: Hệ thống trường học ở Hàn Quốc"
    ]
    note = "Ôn nhanh 5 phút từ vựng vị trí (위, 아래, 앞, 뒤, 옆) bằng cách đặt quyển sách/cây bút lên/dưới/cạnh bàn."
    create_cover_slide(
        prs,
        "CHƯƠNG 3: 도서관이 저기에 있습니다 – BUỔI 9",
        "Trợ từ nơi chốn 에, Câu rủ rê -(으)ㅂ시다, Phát âm & Văn hóa",
        topics,
        note
    )


def build_slide_09(prs):
    """Slide 9: Ngữ pháp 2 – Địa điểm + 에 있다 / 없다 (Trang 86)"""
    slide = create_content_slide_base(prs, "1. Ngữ pháp 2: Nơi chốn + 에 있다 / 없다")

    box = slide.shapes.add_textbox(MARGIN_LEFT, Inches(1.45), CONTENT_WIDTH, Inches(5.4))
    tf = box.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0

    p1 = tf.paragraphs[0]
    p1.line_spacing = 1.3
    p1.space_after = Pt(10)
    add_styled_run(p1, "•  Chữ ", Pt(20), color=COLOR_PRIMARY_TEXT)
    add_styled_run(p1, "에", Pt(22), color=COLOR_ACCENT_2, bold=True, is_korean=True)
    add_styled_run(p1, " dịch là ", Pt(20), color=COLOR_PRIMARY_TEXT)
    add_styled_run(p1, "\"ở / tại\"", Pt(20), color=COLOR_ACCENT_1, bold=True)
    add_styled_run(p1, ", gắn sau từ chỉ nơi chốn hoặc vị trí để báo người/vật đang ", Pt(20), color=COLOR_PRIMARY_TEXT)
    add_styled_run(p1, "có mặt (đứng yên)", Pt(20), color=COLOR_ACCENT_1, bold=True)
    add_styled_run(p1, " ở đâu.", Pt(20), color=COLOR_PRIMARY_TEXT)

    p2 = tf.add_paragraph()
    p2.line_spacing = 1.3
    p2.space_after = Pt(22)
    add_styled_run(p2, "•  Câu hỏi vị trí:  ", Pt(20), color=COLOR_PRIMARY_TEXT)
    add_styled_run(p2, "어디에 있습니까?", Pt(23), color=COLOR_ACCENT_2, bold=True, is_korean=True)
    add_styled_run(p2, "  (Ở đâu vậy?)", Pt(20), color=COLOR_PRIMARY_TEXT)

    p_hd = tf.add_paragraph()
    p_hd.space_after = Pt(10)
    add_styled_run(p_hd, "Ví dụ mẫu:", Pt(21), color=COLOR_ACCENT_1, bold=True)

    examples = [
        ("책상이 교실에 있습니다.", "Cái bàn ở trong phòng học."),
        ("친구가 집에 있습니다.", "Bạn tôi đang ở nhà."),
        ("책이 책상 위에 있습니다.", "Quyển sách ở trên bàn."),
        ("식당이 도서관 뒤에 있습니다.", "Nhà hàng ở phía sau thư viện.")
    ]
    for kr_s, vi_s in examples:
        p_ex = tf.add_paragraph()
        p_ex.line_spacing = 1.3
        p_ex.space_after = Pt(10)
        add_styled_run(p_ex, f"•  {kr_s}  ", Pt(23), color=COLOR_ACCENT_1, bold=True, is_korean=True)
        add_styled_run(p_ex, f"({vi_s})", Pt(20), color=COLOR_PRIMARY_TEXT)


def build_slide_10(prs):
    """Slide 10: Luyện tập tả vị trí đồ vật (Trang 90)"""
    slide = create_content_slide_base(
        prs,
        "Thực hành hỏi – đáp vị trí đồ vật",
        "Chiếu tranh phòng của Seung-hee (Trang 90) và gọi học sinh hỏi đáp theo cặp (침대 위에 고양이와 바지가 있습니다, 의자 위에 가방과 양말이 있습니다)."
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
        ("A:", "방에 무엇이 있습니까?", "Trong phòng có gì vậy?"),
        ("B:", "방에 책상과 의자가 있습니다.", "Trong phòng có bàn và ghế."),
        ("A:", "책상 위에는 무엇이 있습니까?", "Trên bàn thì có gì?"),
        ("B:", "연필과 책이 있습니다.", "Có bút chì và sách.")
    ]

    for i, (speaker, kr_txt, vi_txt) in enumerate(dialogue):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.line_spacing = 1.3
        p.space_after = Pt(18)

        add_styled_run(p, f"{speaker}  ", Pt(22), color=COLOR_ACCENT_2 if speaker == "A:" else COLOR_ACCENT_1, bold=True)
        add_styled_run(p, kr_txt, Pt(24), color=COLOR_PRIMARY_TEXT, bold=True, is_korean=True)
        add_styled_run(p, f"\n       ({vi_txt})", Pt(19), color=COLOR_PRIMARY_TEXT, italic=True)


def build_slide_11(prs):
    """Slide 11: Ngữ pháp 3 – Câu rủ rê -(으)ㅂ시다 (Trang 87)"""
    slide = create_content_slide_base(prs, "2. Ngữ pháp 3: Động từ + -(으)ㅂ시다")

    box = slide.shapes.add_textbox(MARGIN_LEFT, Inches(1.42), CONTENT_WIDTH, Inches(4.2))
    tf = box.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0

    p1 = tf.paragraphs[0]
    p1.line_spacing = 1.3
    p1.space_after = Pt(12)
    add_styled_run(p1, "•  Nghĩa là ", Pt(20), color=COLOR_PRIMARY_TEXT)
    add_styled_run(p1, "\"Chúng ta cùng... nhé / ... đi\"", Pt(20), color=COLOR_ACCENT_2, bold=True)
    add_styled_run(p1, ", dùng khi rủ người khác cùng làm gì.", Pt(20), color=COLOR_PRIMARY_TEXT)

    p_hd1 = tf.add_paragraph()
    p_hd1.space_after = Pt(6)
    add_styled_run(p_hd1, "Quy tắc gắn (sau khi bỏ 다):", Pt(21), color=COLOR_ACCENT_1, bold=True)

    p_r1 = tf.add_paragraph()
    p_r1.line_spacing = 1.3
    p_r1.space_after = Pt(6)
    add_styled_run(p_r1, "•  ", Pt(20), color=COLOR_PRIMARY_TEXT)
    add_styled_run(p_r1, "KHÔNG", Pt(20), color=COLOR_ACCENT_2, bold=True)
    add_styled_run(p_r1, " có batchim  →  gắn ", Pt(20), color=COLOR_PRIMARY_TEXT)
    add_styled_run(p_r1, "-ㅂ시다", Pt(22), color=COLOR_ACCENT_1, bold=True, is_korean=True)
    add_styled_run(p_r1, "   (", Pt(19), color=COLOR_PRIMARY_TEXT)
    add_styled_run(p_r1, "가다", Pt(21), color=COLOR_ACCENT_1, is_korean=True)
    add_styled_run(p_r1, " → ", Pt(19), color=COLOR_COVER_ACCENT, bold=True)
    add_styled_run(p_r1, "갑시다", Pt(22), color=COLOR_ACCENT_1, bold=True, is_korean=True)
    add_styled_run(p_r1, " – Cùng đi nhé)", Pt(19), color=COLOR_PRIMARY_TEXT)

    p_r2 = tf.add_paragraph()
    p_r2.line_spacing = 1.3
    p_r2.space_after = Pt(16)
    add_styled_run(p_r2, "•  ", Pt(20), color=COLOR_PRIMARY_TEXT)
    add_styled_run(p_r2, "CÓ", Pt(20), color=COLOR_ACCENT_2, bold=True)
    add_styled_run(p_r2, " batchim  →  gắn ", Pt(20), color=COLOR_PRIMARY_TEXT)
    add_styled_run(p_r2, "-읍시다", Pt(22), color=COLOR_ACCENT_1, bold=True, is_korean=True)
    add_styled_run(p_r2, "   (", Pt(19), color=COLOR_PRIMARY_TEXT)
    add_styled_run(p_r2, "먹다", Pt(21), color=COLOR_ACCENT_1, is_korean=True)
    add_styled_run(p_r2, " → ", Pt(19), color=COLOR_COVER_ACCENT, bold=True)
    add_styled_run(p_r2, "먹읍시다", Pt(22), color=COLOR_ACCENT_1, bold=True, is_korean=True)
    add_styled_run(p_r2, " – Cùng ăn nhé)", Pt(19), color=COLOR_PRIMARY_TEXT)

    p_hd2 = tf.add_paragraph()
    p_hd2.space_after = Pt(6)
    add_styled_run(p_hd2, "Ví dụ mẫu:", Pt(21), color=COLOR_ACCENT_1, bold=True)

    examples = [
        ("도서관에 갑시다.", "Chúng ta cùng đến thư viện đi."),
        ("의자에 앉읍시다.", "Chúng ta cùng ngồi xuống ghế đi.")
    ]
    for kr_s, vi_s in examples:
        p_ex = tf.add_paragraph()
        p_ex.line_spacing = 1.3
        p_ex.space_after = Pt(6)
        add_styled_run(p_ex, f"•  {kr_s}  ", Pt(22), color=COLOR_ACCENT_1, bold=True, is_korean=True)
        add_styled_run(p_ex, f"({vi_s})", Pt(19), color=COLOR_PRIMARY_TEXT)

    tip_lines = [[
        ("Động từ có chữ ", COLOR_PRIMARY_TEXT, False, False),
        ("ㄹ", COLOR_ACCENT_2, True, True),
        (" ở đáy thì ", COLOR_PRIMARY_TEXT, False, False),
        ("bỏ ㄹ", COLOR_ACCENT_2, True, False),
        (" rồi gắn -ㅂ시다  (", COLOR_PRIMARY_TEXT, False, False),
        ("살다", COLOR_ACCENT_1, True, True),
        (" → ", COLOR_COVER_ACCENT, True, False),
        ("삽시다", COLOR_ACCENT_1, True, True),
        (" – Cùng sống nhé).", COLOR_PRIMARY_TEXT, False, False)
    ]]
    add_tip_box(slide, tip_lines, top=Inches(5.8), height=Inches(1.05), label="Bất quy tắc ㄹ")


def build_slide_12(prs):
    """Slide 12: Quy tắc phát âm – Đọc căng chữ ㄱ thành [ㄲ] (Trang 91)"""
    slide = create_content_slide_base(prs, "3. Quy tắc phát âm chuẩn")

    rule_lines = [[
        ("Khi âm trước kết thúc bằng ", COLOR_PRIMARY_TEXT, False, False),
        ("ㄱ, ㄷ, ㅂ", COLOR_ACCENT_1, True, True),
        (" mà âm sau bắt đầu bằng chữ ", COLOR_PRIMARY_TEXT, False, False),
        ("ㄱ", COLOR_ACCENT_1, True, True),
        ("  →  Chữ ", COLOR_PRIMARY_TEXT, False, False),
        ("ㄱ", COLOR_ACCENT_1, True, True),
        (" đọc mạnh/gắt thành ", COLOR_PRIMARY_TEXT, False, False),
        ("[ㄲ]", COLOR_ACCENT_2, True, True),
        (".", COLOR_PRIMARY_TEXT, False, False)
    ]]
    add_tip_box(slide, rule_lines, top=Inches(1.45), height=Inches(0.95), label="Mẹo nhớ")

    words = [
        ("학교", "[학꾜]", "Trường học", ""),
        ("체육관", "[체육꽌]", "Phòng tập thể dục", ""),
        ("떡국", "[떡꾹]", "Canh bánh gạo", ""),
        ("식당", "[식땅]", "Nhà hàng", "Chữ ㄷ sau ㄱ cũng đọc căng thành [ㄸ]")
    ]

    box = slide.shapes.add_textbox(MARGIN_LEFT, Inches(2.7), CONTENT_WIDTH, Inches(4.0))
    tf = box.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_top = 0

    for i, (kr, pron, vi, note) in enumerate(words):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.line_spacing = 1.35
        p.space_after = Pt(18)
        add_styled_run(p, f"•  {kr}  ", Pt(28), color=COLOR_ACCENT_1, bold=True, is_korean=True)
        add_styled_run(p, "→  đọc là  ", Pt(20), color=COLOR_PRIMARY_TEXT)
        add_styled_run(p, f"{pron}  ", Pt(26), color=COLOR_ACCENT_2, bold=True, is_korean=True)
        add_styled_run(p, f"({vi})", Pt(20), color=COLOR_PRIMARY_TEXT)
        if note:
            add_styled_run(p, f"  —  {note}", Pt(18), color=COLOR_ACCENT_2, italic=True)


def build_slide_13(prs):
    """Slide 13: Tìm hiểu văn hóa – Hệ thống trường học Hàn Quốc (Trang 92)"""
    slide = create_content_slide_base(prs, "4. Hệ thống giáo dục ở Hàn Quốc")

    levels = [
        ("1. ", "초등학교", " (Tiểu học):", "6 năm", ""),
        ("2. ", "중학교", " (Trung học cơ sở):", "3 năm", "Giáo dục bắt buộc"),
        ("3. ", "고등학교", " (Trung học phổ thông):", "3 năm", ""),
        ("4. ", "대학교", " (Đại học):", "4 năm", "hoặc Cao đẳng 2 năm")
    ]

    box = slide.shapes.add_textbox(MARGIN_LEFT, Inches(1.55), CONTENT_WIDTH, Inches(3.8))
    tf = box.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0

    for i, (num, kr, vi, dur, note) in enumerate(levels):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.line_spacing = 1.35
        p.space_after = Pt(18)

        add_styled_run(p, num, Pt(22), color=COLOR_PRIMARY_TEXT, bold=True)
        add_styled_run(p, kr, Pt(26), color=COLOR_ACCENT_1, bold=True, is_korean=True)
        add_styled_run(p, f"{vi}  ", Pt(21), color=COLOR_PRIMARY_TEXT)
        add_styled_run(p, dur, Pt(22), color=COLOR_ACCENT_2, bold=True)
        if note:
            add_styled_run(p, f"  ({note})", Pt(19), color=COLOR_PRIMARY_TEXT, italic=True)

    tip_lines = [[
        ("Một năm học có ", COLOR_PRIMARY_TEXT, False, False),
        ("2 học kỳ", COLOR_ACCENT_1, True, False),
        (" (Học kỳ 1 bắt đầu tháng 3, Học kỳ 2 bắt đầu tháng 9), xen giữa là kỳ nghỉ hè và nghỉ đông.", COLOR_PRIMARY_TEXT, False, False)
    ]]
    add_tip_box(slide, tip_lines, top=Inches(5.8), height=Inches(1.05), label="Thông tin thêm")


def build_slide_14(prs):
    """Slide 14: Tổng kết Chương 3 & Bài tập trên Website"""
    slide = create_content_slide_base(prs, "Tổng kết Chương 3 – Luyện tập tại nhà")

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
    add_styled_run(p1, "•  Từ vựng địa điểm trường học, từ chỉ thị (", Pt(20), color=COLOR_PRIMARY_TEXT)
    add_styled_run(p1, "여기/거기/저기, 이것/그것/저것", Pt(20), color=COLOR_ACCENT_1, bold=True, is_korean=True)
    add_styled_run(p1, "), vị trí và 6 cặp tính từ trái nghĩa.", Pt(20), color=COLOR_PRIMARY_TEXT)

    p2 = tf.add_paragraph()
    p2.line_spacing = 1.3
    p2.space_after = Pt(8)
    add_styled_run(p2, "•  Trợ từ chủ ngữ ", Pt(20), color=COLOR_PRIMARY_TEXT)
    add_styled_run(p2, "이/가", Pt(21), color=COLOR_ACCENT_1, bold=True, is_korean=True)
    add_styled_run(p2, ", trợ từ nơi chốn ", Pt(20), color=COLOR_PRIMARY_TEXT)
    add_styled_run(p2, "에 있다/없다", Pt(21), color=COLOR_ACCENT_1, bold=True, is_korean=True)
    add_styled_run(p2, ", liên từ ", Pt(20), color=COLOR_PRIMARY_TEXT)
    add_styled_run(p2, "와/과", Pt(21), color=COLOR_ACCENT_1, bold=True, is_korean=True)
    add_styled_run(p2, ", câu rủ rê ", Pt(20), color=COLOR_PRIMARY_TEXT)
    add_styled_run(p2, "-(으)ㅂ시다", Pt(21), color=COLOR_ACCENT_1, bold=True, is_korean=True)
    add_styled_run(p2, ".", Pt(20), color=COLOR_PRIMARY_TEXT)

    p3 = tf.add_paragraph()
    p3.line_spacing = 1.3
    p3.space_after = Pt(24)
    add_styled_run(p3, "•  Phát âm: ", Pt(20), color=COLOR_PRIMARY_TEXT)
    add_styled_run(p3, "학교", Pt(21), color=COLOR_ACCENT_1, bold=True, is_korean=True)
    add_styled_run(p3, "  →  ", Pt(20), color=COLOR_COVER_ACCENT, bold=True)
    add_styled_run(p3, "[학꾜]", Pt(21), color=COLOR_ACCENT_2, bold=True, is_korean=True)
    add_styled_run(p3, ".", Pt(20), color=COLOR_PRIMARY_TEXT)

    p_hd2 = tf.add_paragraph()
    p_hd2.space_after = Pt(10)
    add_styled_run(p_hd2, "Nhiệm vụ về nhà:", Pt(22), color=COLOR_ACCENT_2, bold=True)

    p_hw1 = tf.add_paragraph()
    p_hw1.line_spacing = 1.3
    p_hw1.space_after = Pt(8)
    add_styled_run(p_hw1, "1.  Hoàn thành phần ", Pt(20), color=COLOR_PRIMARY_TEXT)
    add_styled_run(p_hw1, "Tự học", Pt(20), color=COLOR_ACCENT_1, bold=True, italic=True)
    add_styled_run(p_hw1, " trong giáo trình (Trang 93).", Pt(20), color=COLOR_PRIMARY_TEXT)

    p_hw2 = tf.add_paragraph()
    p_hw2.line_spacing = 1.3
    add_styled_run(p_hw2, "2.  Quét mã QR vào Website luyện Flashcard vị trí – tính từ & làm trắc nghiệm Chương 3.", Pt(20), color=COLOR_PRIMARY_TEXT)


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

    print(f"Bắt đầu khởi tạo {len(slide_builders)} slide Chương 3...")
    for idx, builder in enumerate(slide_builders, start=1):
        builder(prs)
        print(f" - Đã tạo Slide {idx}")

    apply_global_font_rules(prs)

    output_dir = "output_pptx"
    os.makedirs(output_dir, exist_ok=True)
    output_path = os.path.join(output_dir, "Bai_03_Chapter3.pptx")

    prs.save(output_path)
    print(f"\nXuất file thành công! Đường dẫn: {output_path}")
    print(f"Tổng số slide: {len(prs.slides)}")


if __name__ == "__main__":
    main()
