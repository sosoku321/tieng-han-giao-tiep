"""
Script tạo file PowerPoint Bai_00_Hangeul.pptx tuân thủ nghiêm ngặt SLIDE_RULES.md (Cập nhật Mục 4 mới):
- Widescreen 16:9 (13.333" x 7.5")
- Bảng màu: Nền content #FAF8F5, Nền cover #2B5B6C, Chữ chính #2D3142, Nhấn 1 #1F4E5F, Nhấn 2 #C84B31, Hộp mẹo #F4EFE6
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

# --- QUY CHUẨN FONT THEO MỤC 4 MỚI ---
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

    # Thiết lập a:latin
    latin_elem = rPr.find('{http://schemas.openxmlformats.org/drawingml/2006/main}latin')
    if latin_elem is None:
        latin_elem = parse_xml(
            f'<a:latin xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" typeface="{target_font}"/>'
        )
        rPr.append(latin_elem)
    else:
        latin_elem.set('typeface', target_font)

    # Thiết lập a:ea (East Asian Font) là Malgun Gothic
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


def create_cover_slide(prs, session_num, session_title, topics, speaker_note=""):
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
    set_p_text(p_tag, "GIÁO TRÌNH TIẾNG HÀN THỰC HÀNH 1", font_size=Pt(16), bold=True, color=COLOR_COVER_ACCENT)

    # Tiêu đề chính
    title_box = slide.shapes.add_textbox(MARGIN_LEFT, Inches(2.05), CONTENT_WIDTH, Inches(1.2))
    tf_title = title_box.text_frame
    tf_title.word_wrap = True
    p_title = tf_title.paragraphs[0]
    set_p_text(p_title, f"BẢNG CHỮ CÁI TIẾNG HÀN (HANGEUL) – BUỔI {session_num}", font_size=Pt(36), bold=True, color=COLOR_COVER_TEXT)

    # Tiêu đề phụ buổi học
    sub_box = slide.shapes.add_textbox(MARGIN_LEFT, Inches(3.25), CONTENT_WIDTH, Inches(0.6))
    tf_sub = sub_box.text_frame
    tf_sub.word_wrap = True
    p_sub = tf_sub.paragraphs[0]
    set_p_text(p_sub, session_title.upper(), font_size=Pt(22), bold=True, color=COLOR_COVER_ACCENT)

    # Đường phân cách mảnh
    div_line = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE,
        MARGIN_LEFT, Inches(4.05), Inches(8.5), Inches(0.02)
    )
    div_line.fill.solid()
    div_line.fill.fore_color.rgb = COLOR_LINE
    div_line.line.fill.background()

    # Danh sách nội dung chính
    content_box = slide.shapes.add_textbox(MARGIN_LEFT, Inches(4.25), CONTENT_WIDTH, Inches(2.5))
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

    # Đường kẻ ngang mảnh #D6CFC7 phía dưới tiêu đề (không vẽ banner hộp nặng nề)
    line = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE,
        MARGIN_LEFT, Inches(1.25), CONTENT_WIDTH, Inches(0.02)
    )
    line.fill.solid()
    line.fill.fore_color.rgb = COLOR_LINE
    line.line.fill.background()

    add_speaker_note(slide, speaker_note)
    return slide


def add_tip_box(slide, text, top=Inches(6.05), height=Inches(0.9), label="Mẹo nhớ"):
    """Thêm hộp mẹo/lưu ý duy nhất trên slide: nền #F4EFE6, không viền, chữ than chì."""
    box = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE,
        MARGIN_LEFT, top, CONTENT_WIDTH, height
    )
    box.fill.solid()
    box.fill.fore_color.rgb = COLOR_TIP_BG
    box.line.fill.background()

    tf = box.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    tf.margin_left = Inches(0.25)
    tf.margin_right = Inches(0.25)
    tf.margin_top = Inches(0.1)
    tf.margin_bottom = Inches(0.1)

    p = tf.paragraphs[0]
    p.line_spacing = 1.25
    r_lbl = p.add_run()
    r_lbl.text = f"★ {label}: "
    set_run_fonts(r_lbl, is_korean=False)
    r_lbl.font.size = Pt(17)
    r_lbl.font.bold = True
    r_lbl.font.color.rgb = COLOR_ACCENT_2

    r_txt = p.add_run()
    r_txt.text = text
    set_run_fonts(r_txt, is_korean=False)
    r_txt.font.size = Pt(17)
    r_txt.font.color.rgb = COLOR_PRIMARY_TEXT


# ==========================================
# CÁC HÀM XÂY DỰNG TỪNG SLIDE CỤ THỂ
# ==========================================

def build_slide_01(prs):
    """Slide 1: Trang bìa Buổi 1"""
    topics = [
        "Nguyên lý tạo chữ & Quy tắc viết",
        "10 Nguyên âm cơ bản",
        "14 Phụ âm cơ bản & 5 Phụ âm căng"
    ]
    note = "Giới thiệu nhanh mục tiêu buổi học (học xong buổi 1 có thể đọc được các từ không có phụ âm cuối)."
    create_cover_slide(prs, 1, "Nguyên âm cơ bản & Phụ âm cơ bản – Bật hơi – Căng", topics, note)


def build_slide_02(prs):
    """Slide 2: Nguồn gốc & Quy tắc viết Hangeul"""
    slide = create_content_slide_base(
        prs,
        "3 Quy tắc vàng khi viết chữ Hàn",
        "Giải thích nhanh 3 yếu tố tạo nguyên âm (Trời ., Đất ㅡ, Người ㅣ) và 5 phụ âm gốc mô phỏng cơ quan phát âm (ㄱ, ㄴ, ㅁ, ㅅ, ㅇ)."
    )

    box = slide.shapes.add_textbox(MARGIN_LEFT, Inches(1.5), CONTENT_WIDTH, Inches(4.3))
    tf = box.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0

    rules = [
        ("1. Cấu tạo khoa học:", " Vua Sejong sáng tạo năm 1443; ghép từ ", "Phụ âm + Nguyên âm", " tạo thành 1 khối âm tiết hoàn chỉnh."),
        ("2. Thứ tự nét viết:", " Viết theo chiều từ ", "Trái sang Phải (→)", " và từ ", "Trên xuống Dưới (↓)", "."),
        ("3. Quy tắc âm câm ㅇ:", " Nguyên âm không đứng một mình; phải mượn chữ ", "ㅇ (âm câm, không đọc)", " đứng phía trước hoặc đứng phía trên.")
    ]

    for i, r in enumerate(rules):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.line_spacing = 1.3
        p.space_after = Pt(20)

        # Tiêu đề quy tắc
        r_title = p.add_run()
        r_title.text = r[0]
        set_run_fonts(r_title, is_korean=False)
        r_title.font.size = Pt(21)
        r_title.font.bold = True
        r_title.font.color.rgb = COLOR_ACCENT_1

        # Nội dung kèm điểm nhấn
        for part in r[1:]:
            r_body = p.add_run()
            r_body.text = str(part)
            is_kr = is_pure_korean(str(part))
            set_run_fonts(r_body, is_korean=is_kr)
            r_body.font.size = Pt(20)
            if "Phụ âm + Nguyên âm" in part or "Trái sang Phải" in part or "Trên xuống Dưới" in part or "ㅇ" in part:
                r_body.font.bold = True
                r_body.font.color.rgb = COLOR_ACCENT_1
            else:
                r_body.font.color.rgb = COLOR_PRIMARY_TEXT

    add_tip_box(
        slide,
        "Nét ngang viết từ trái sang phải, nét dọc viết từ trên xuống dưới. Chữ ㅇ khi đứng đầu âm tiết chỉ là 'người giữ chỗ'!"
    )


def build_slide_03(prs):
    """Slide 3: 10 Nguyên âm cơ bản – Nhóm nét dọc (5 chữ)"""
    slide = create_content_slide_base(
        prs,
        "5 Nguyên âm nét dọc (Viết bên phải chữ ㅇ)",
        "Cho học sinh luyện khẩu hình phân biệt rõ ㅏ và ㅓ."
    )

    items = [
        ("ㅏ", "아", "a", "Âm mở rộng tự nhiên"),
        ("ㅑ", "야", "ya", "Ghép nhanh: i + a"),
        ("ㅓ", "어", "ơ", "Mở rộng khẩu hình hơn chữ 'ơ' tiếng Việt"),
        ("ㅕ", "여", "yơ", "Ghép nhanh: i + ơ"),
        ("ㅣ", "이", "i", "Đọc nhẹ nhàng như chữ 'i' tiếng Việt")
    ]

    start_top = Inches(1.5)
    row_height = Inches(0.86)

    for i, (letter, with_ieung, rom, note) in enumerate(items):
        y = start_top + i * row_height
        box = slide.shapes.add_textbox(MARGIN_LEFT, y, CONTENT_WIDTH, Inches(0.78))
        tf = box.text_frame
        tf.word_wrap = True
        tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
        p = tf.paragraphs[0]
        p.line_spacing = 1.2

        # Chữ cái lớn 44pt (Malgun Gothic)
        r1 = p.add_run()
        r1.text = f"{letter}  "
        set_run_fonts(r1, is_korean=True)
        r1.font.size = Pt(44)
        r1.font.bold = True
        r1.font.color.rgb = COLOR_ACCENT_1

        # Dạng ghép ㅇ (Malgun Gothic)
        r2 = p.add_run()
        r2.text = f"({with_ieung})   "
        set_run_fonts(r2, is_korean=True)
        r2.font.size = Pt(28)
        r2.font.color.rgb = COLOR_ACCENT_1

        # Mũi tên (Arial)
        r_arr = p.add_run()
        r_arr.text = "→   Đọc là: "
        set_run_fonts(r_arr, is_korean=False)
        r_arr.font.size = Pt(21)
        r_arr.font.color.rgb = COLOR_PRIMARY_TEXT

        # Phát âm (Arial)
        r3 = p.add_run()
        r3.text = f"{rom}  "
        set_run_fonts(r3, is_korean=False)
        r3.font.size = Pt(24)
        r3.font.bold = True
        r3.font.color.rgb = COLOR_ACCENT_2

        # Ghi chú nhỏ (Arial)
        r4 = p.add_run()
        r4.text = f"({note})"
        set_run_fonts(r4, is_korean=False)
        r4.font.size = Pt(19)
        r4.font.italic = True
        r4.font.color.rgb = COLOR_PRIMARY_TEXT

    add_tip_box(
        slide,
        "Các nguyên âm nét dọc luôn nằm ở BÊN PHẢI phụ âm (Ví dụ: 아, 야, 어, 여, 이). Khi đọc, mở rộng khẩu hình tự nhiên.",
        label="Quy tắc vị trí"
    )


def build_slide_04(prs):
    """Slide 4: 10 Nguyên âm cơ bản – Nhóm nét ngang (5 chữ)"""
    slide = create_content_slide_base(
        prs,
        "5 Nguyên âm nét ngang (Viết bên dưới chữ ㅇ)",
        "Lưu ý học viên lớn tuổi không viết ㅇ bên trái các nguyên âm ngang này."
    )

    items = [
        ("ㅗ", "오", "ô", "Tròn môi"),
        ("ㅛ", "요", "yô", "Ghép nhanh: i + ô"),
        ("ㅜ", "우", "u", "Chu môi ra phía trước"),
        ("ㅠ", "유", "yu", "Ghép nhanh: i + u"),
        ("ㅡ", "으", "ư", "Kéo ngang khóe miệng sang hai bên")
    ]

    start_top = Inches(1.5)
    row_height = Inches(0.86)

    for i, (letter, with_ieung, rom, note) in enumerate(items):
        y = start_top + i * row_height
        box = slide.shapes.add_textbox(MARGIN_LEFT, y, CONTENT_WIDTH, Inches(0.78))
        tf = box.text_frame
        tf.word_wrap = True
        tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
        p = tf.paragraphs[0]
        p.line_spacing = 1.2

        # Chữ cái lớn 44pt (Malgun Gothic)
        r1 = p.add_run()
        r1.text = f"{letter}  "
        set_run_fonts(r1, is_korean=True)
        r1.font.size = Pt(44)
        r1.font.bold = True
        r1.font.color.rgb = COLOR_ACCENT_1

        # Dạng ghép ㅇ (Malgun Gothic)
        r2 = p.add_run()
        r2.text = f"({with_ieung})   "
        set_run_fonts(r2, is_korean=True)
        r2.font.size = Pt(28)
        r2.font.color.rgb = COLOR_ACCENT_1

        # Mũi tên (Arial)
        r_arr = p.add_run()
        r_arr.text = "→   Đọc là: "
        set_run_fonts(r_arr, is_korean=False)
        r_arr.font.size = Pt(21)
        r_arr.font.color.rgb = COLOR_PRIMARY_TEXT

        # Phát âm (Arial)
        r3 = p.add_run()
        r3.text = f"{rom}  "
        set_run_fonts(r3, is_korean=False)
        r3.font.size = Pt(24)
        r3.font.bold = True
        r3.font.color.rgb = COLOR_ACCENT_2

        # Ghi chú nhỏ (Arial)
        r4 = p.add_run()
        r4.text = f"({note})"
        set_run_fonts(r4, is_korean=False)
        r4.font.size = Pt(19)
        r4.font.italic = True
        r4.font.color.rgb = COLOR_PRIMARY_TEXT

    add_tip_box(
        slide,
        "Các nguyên âm nét ngang luôn nằm ở BÊN DƯỚI phụ âm (Ví dụ: 오, 요, 우, 유, 으). Tuyệt đối không viết ㅇ bên trái!",
        label="Quy tắc vị trí"
    )


def build_slide_05(prs):
    """Slide 5: Luyện đọc từ vựng Nguyên âm cơ bản (Trang 21–22)"""
    slide = create_content_slide_base(
        prs,
        "Luyện đọc từ ghép Nguyên âm (Không có phụ âm)",
        "Gọi từng học viên đọc to để kiểm tra khả năng nhận mặt 10 nguyên âm."
    )

    col1_words = [
        ("아우", "em trai"),
        ("아이", "đứa trẻ"),
        ("여우", "con cáo"),
        ("오이", "quả dưa chuột")
    ]
    col2_words = [
        ("오", "số 5"),
        ("우유", "sữa"),
        ("이", "số 2")
    ]

    col_width = Inches(5.6)
    col1_left = MARGIN_LEFT
    col2_left = MARGIN_LEFT + Inches(6.1)

    # Cột 1
    box1 = slide.shapes.add_textbox(col1_left, Inches(1.55), col_width, Inches(4.2))
    tf1 = box1.text_frame
    tf1.word_wrap = True
    tf1.margin_left = tf1.margin_right = tf1.margin_top = tf1.margin_bottom = 0

    for i, (kr, vi) in enumerate(col1_words):
        p = tf1.paragraphs[0] if i == 0 else tf1.add_paragraph()
        p.line_spacing = 1.3
        p.space_after = Pt(18)
        
        r_kr = p.add_run()
        r_kr.text = f"•  {kr}  "
        set_run_fonts(r_kr, is_korean=True)
        r_kr.font.size = Pt(32)
        r_kr.font.bold = True
        r_kr.font.color.rgb = COLOR_ACCENT_1

        r_arr = p.add_run()
        r_arr.text = "→   "
        set_run_fonts(r_arr, is_korean=False)
        r_arr.font.size = Pt(21)
        r_arr.font.color.rgb = COLOR_COVER_ACCENT

        r_vi = p.add_run()
        r_vi.text = vi
        set_run_fonts(r_vi, is_korean=False)
        r_vi.font.size = Pt(22)
        r_vi.font.color.rgb = COLOR_PRIMARY_TEXT

    # Cột 2
    box2 = slide.shapes.add_textbox(col2_left, Inches(1.55), col_width, Inches(4.2))
    tf2 = box2.text_frame
    tf2.word_wrap = True
    tf2.margin_left = tf2.margin_right = tf2.margin_top = tf2.margin_bottom = 0

    for i, (kr, vi) in enumerate(col2_words):
        p = tf2.paragraphs[0] if i == 0 else tf2.add_paragraph()
        p.line_spacing = 1.3
        p.space_after = Pt(18)
        
        r_kr = p.add_run()
        r_kr.text = f"•  {kr}  "
        set_run_fonts(r_kr, is_korean=True)
        r_kr.font.size = Pt(32)
        r_kr.font.bold = True
        r_kr.font.color.rgb = COLOR_ACCENT_1

        r_arr = p.add_run()
        r_arr.text = "→   "
        set_run_fonts(r_arr, is_korean=False)
        r_arr.font.size = Pt(21)
        r_arr.font.color.rgb = COLOR_COVER_ACCENT

        r_vi = p.add_run()
        r_vi.text = vi
        set_run_fonts(r_vi, is_korean=False)
        r_vi.font.size = Pt(22)
        r_vi.font.color.rgb = COLOR_PRIMARY_TEXT

    add_tip_box(
        slide,
        "Ghép liền luồng hơi giữa các âm tiết. Chữ ㅇ đứng đầu là âm câm nên chỉ phát âm đúng giá trị của nguyên âm đi kèm.",
        label="Cách đọc chuẩn"
    )


def build_slide_06(prs):
    """Slide 6: Phụ âm – Nhóm 1: Đối chiếu Thường – Bật hơi – Căng"""
    slide = create_content_slide_base(
        prs,
        "4 Bộ ba Phụ âm (Thường – Bật hơi – Căng)",
        "Dùng tờ giấy mỏng đặt trước miệng để học sinh thấy sự khác biệt luồng hơi giữa 3 cột."
    )

    table_shape = slide.shapes.add_table(5, 3, MARGIN_LEFT, Inches(1.45), CONTENT_WIDTH, Inches(4.1))
    table = table_shape.table
    table.columns[0].width = Inches(3.91)
    table.columns[1].width = Inches(3.91)
    table.columns[2].width = Inches(3.91)

    headers = [
        "Phụ âm thường (Đọc nhẹ)",
        "Phụ âm bật hơi (Đẩy mạnh hơi)",
        "Phụ âm căng (Nhấn mạnh, không hơi)"
    ]

    rows_data = [
        ([("ㄱ", Pt(28), COLOR_ACCENT_1, True, True), ("  [g / k]", Pt(19), COLOR_PRIMARY_TEXT, False, False)],
         [("ㅋ", Pt(28), COLOR_ACCENT_1, True, True), ("  [kh]", Pt(19), COLOR_ACCENT_2, True, False)],
         [("ㄲ", Pt(28), COLOR_ACCENT_1, True, True), ("  [c / k căng]", Pt(19), COLOR_PRIMARY_TEXT, False, False)]),

        ([("ㄷ", Pt(28), COLOR_ACCENT_1, True, True), ("  [d / t]", Pt(19), COLOR_PRIMARY_TEXT, False, False)],
         [("ㅌ", Pt(28), COLOR_ACCENT_1, True, True), ("  [th]", Pt(19), COLOR_ACCENT_2, True, False)],
         [("ㄸ", Pt(28), COLOR_ACCENT_1, True, True), ("  [t căng]", Pt(19), COLOR_PRIMARY_TEXT, False, False)]),

        ([("ㅂ", Pt(28), COLOR_ACCENT_1, True, True), ("  [b / p]", Pt(19), COLOR_PRIMARY_TEXT, False, False)],
         [("ㅍ", Pt(28), COLOR_ACCENT_1, True, True), ("  [ph]", Pt(19), COLOR_ACCENT_2, True, False)],
         [("ㅃ", Pt(28), COLOR_ACCENT_1, True, True), ("  [p căng]", Pt(19), COLOR_PRIMARY_TEXT, False, False)]),

        ([("ㅈ", Pt(28), COLOR_ACCENT_1, True, True), ("  [ch nhẹ / j]", Pt(19), COLOR_PRIMARY_TEXT, False, False)],
         [("ㅊ", Pt(28), COLOR_ACCENT_1, True, True), ("  [ch bật hơi]", Pt(19), COLOR_ACCENT_2, True, False)],
         [("ㅉ", Pt(28), COLOR_ACCENT_1, True, True), ("  [ch căng]", Pt(19), COLOR_PRIMARY_TEXT, False, False)])
    ]

    # Định dạng Header (Arial cho tiếng Việt)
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

    # Định dạng nội dung ô
    for r_idx, row_cells in enumerate(rows_data, start=1):
        for c_idx, runs in enumerate(row_cells):
            cell = table.cell(r_idx, c_idx)
            cell.fill.solid()
            cell.fill.fore_color.rgb = COLOR_BG_CONTENT
            set_cell_border(cell, bottom=(COLOR_TABLE_BORDER, 12700))
            tf = cell.text_frame
            tf.word_wrap = True
            tf.vertical_anchor = MSO_ANCHOR.MIDDLE
            p = tf.paragraphs[0]
            p.alignment = PP_ALIGN.CENTER
            for txt, sz, col, bld, is_kr in runs:
                run = p.add_run()
                run.text = txt
                set_run_fonts(run, is_korean=is_kr)
                run.font.size = sz
                run.font.color.rgb = col
                run.font.bold = bld

    add_tip_box(
        slide,
        "ㄱ, ㄷ, ㅂ, ㅈ đứng đầu từ đọc hơi bật nhẹ; đứng giữa 2 nguyên âm đọc mềm thành [g, d, b, j].",
        top=Inches(5.95),
        height=Inches(0.95),
        label="Mẹo nhớ"
    )


def build_slide_07(prs):
    """Slide 7: Phụ âm – Nhóm 2: Các phụ âm còn lại (7 chữ)"""
    slide = create_content_slide_base(
        prs,
        "7 Phụ âm còn lại trong bảng Hangeul",
        "Nhấn mạnh cách phân biệt ㅅ (x nhẹ, thoát hơi) và ㅆ (x gắt, căng)."
    )

    items = [
        ("ㄴ", "đọc như  ", "n", ""),
        ("ㄹ", "đọc như  ", "r / l", "(đầu từ đọc gần r/l nhẹ, giữa nguyên âm đọc r)"),
        ("ㅁ", "đọc như  ", "m", ""),
        ("ㅅ", "đọc như  ", "x / s", "(đi với ㅣ, ㅑ, ㅕ, ㅛ, ㅠ đọc nhẹ thành sh)"),
        ("ㅆ", "đọc như  ", "x mạnh / căng", "(gắt giọng, căng cơ họng)"),
        ("ㅇ", "đứng đầu = ", "âm câm", "; đứng cuối = ng"),
        ("ㅎ", "đọc như  ", "h", "")
    ]

    start_top = Inches(1.4)
    row_height = Inches(0.63)

    for i, (letter, prefix, main_snd, suffix) in enumerate(items):
        y = start_top + i * row_height
        box = slide.shapes.add_textbox(MARGIN_LEFT, y, CONTENT_WIDTH, Inches(0.58))
        tf = box.text_frame
        tf.word_wrap = True
        tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
        p = tf.paragraphs[0]
        p.line_spacing = 1.2

        # Chữ cái 36pt (Malgun Gothic)
        r1 = p.add_run()
        r1.text = f"•  {letter}   "
        set_run_fonts(r1, is_korean=True)
        r1.font.size = Pt(36)
        r1.font.bold = True
        r1.font.color.rgb = COLOR_ACCENT_1

        # Mũi tên (Arial)
        r_arr = p.add_run()
        r_arr.text = "→   "
        set_run_fonts(r_arr, is_korean=False)
        r_arr.font.size = Pt(20)
        r_arr.font.color.rgb = COLOR_COVER_ACCENT

        # Tiền tố (Arial)
        r_pre = p.add_run()
        r_pre.text = prefix
        set_run_fonts(r_pre, is_korean=False)
        r_pre.font.size = Pt(20)
        r_pre.font.color.rgb = COLOR_PRIMARY_TEXT

        # Âm chính (Arial)
        r_main = p.add_run()
        r_main.text = main_snd
        set_run_fonts(r_main, is_korean=False)
        r_main.font.size = Pt(22)
        r_main.font.bold = True
        r_main.font.color.rgb = COLOR_ACCENT_2

        # Hậu tố / ghi chú (Arial)
        if suffix:
            r_suf = p.add_run()
            r_suf.text = f"  {suffix}"
            set_run_fonts(r_suf, is_korean=False)
            r_suf.font.size = Pt(18)
            r_suf.font.italic = True
            r_suf.font.color.rgb = COLOR_PRIMARY_TEXT

    add_tip_box(
        slide,
        "Phân biệt: Chữ ㅅ đọc nhẹ như 'x' tiếng Việt (thoát hơi thoải mái); chữ ㅆ phát âm căng chặt cổ họng (không đẩy hơi).",
        top=Inches(5.95),
        height=Inches(0.95),
        label="Lưu ý phát âm"
    )


def build_slide_08(prs):
    """Slide 8: Luyện đọc từ vựng Phụ âm (Trang 29–31 & 41)"""
    slide = create_content_slide_base(
        prs,
        "Luyện đọc từ vựng tổng hợp (Phụ âm + Nguyên âm)",
        "Chú ý sửa âm giữa từ cho học sinh: 가구 đọc [ka-gu], 아버지 đọc [a-bơ-ji]."
    )

    # Cột 1: Phụ âm cơ bản & bật hơi (14 từ chia 2 cột nhỏ)
    col1_left = MARGIN_LEFT
    col1_width = Inches(7.5)

    sub_header1 = slide.shapes.add_textbox(col1_left, Inches(1.4), col1_width, Inches(0.4))
    tf_sh1 = sub_header1.text_frame
    tf_sh1.word_wrap = True
    p_sh1 = tf_sh1.paragraphs[0]
    set_p_text(p_sh1, "Nhóm 1: Phụ âm cơ bản & bật hơi", font_size=Pt(20), bold=True, color=COLOR_ACCENT_1, is_korean=False)

    words_c1a = [
        ("가구", "đồ gỗ"),
        ("나라", "đất nước"),
        ("다리", "đôi chân"),
        ("라디오", "radio"),
        ("어머니", "mẹ"),
        ("바나나", "chuối"),
        ("사과", "táo")
    ]
    words_c1b = [
        ("아버지", "bố"),
        ("자두", "mận"),
        ("차", "xe hơi"),
        ("카메라", "máy ảnh"),
        ("타조", "đà điểu"),
        ("파도", "sóng"),
        ("하마", "hà mã")
    ]

    # Phân cột 1a
    box1a = slide.shapes.add_textbox(col1_left, Inches(1.85), Inches(3.6), Inches(4.0))
    tf1a = box1a.text_frame
    tf1a.word_wrap = True
    for i, (kr, vi) in enumerate(words_c1a):
        p = tf1a.paragraphs[0] if i == 0 else tf1a.add_paragraph()
        p.line_spacing = 1.25
        p.space_after = Pt(6)
        r_kr = p.add_run()
        r_kr.text = f"{kr} "
        set_run_fonts(r_kr, is_korean=True)
        r_kr.font.size = Pt(23)
        r_kr.font.bold = True
        r_kr.font.color.rgb = COLOR_ACCENT_1
        
        r_vi = p.add_run()
        r_vi.text = f"({vi})"
        set_run_fonts(r_vi, is_korean=False)
        r_vi.font.size = Pt(18)
        r_vi.font.color.rgb = COLOR_PRIMARY_TEXT

    # Phân cột 1b
    box1b = slide.shapes.add_textbox(col1_left + Inches(3.7), Inches(1.85), Inches(3.6), Inches(4.0))
    tf1b = box1b.text_frame
    tf1b.word_wrap = True
    for i, (kr, vi) in enumerate(words_c1b):
        p = tf1b.paragraphs[0] if i == 0 else tf1b.add_paragraph()
        p.line_spacing = 1.25
        p.space_after = Pt(6)
        r_kr = p.add_run()
        r_kr.text = f"{kr} "
        set_run_fonts(r_kr, is_korean=True)
        r_kr.font.size = Pt(23)
        r_kr.font.bold = True
        r_kr.font.color.rgb = COLOR_ACCENT_1
        
        r_vi = p.add_run()
        r_vi.text = f"({vi})"
        set_run_fonts(r_vi, is_korean=False)
        r_vi.font.size = Pt(18)
        r_vi.font.color.rgb = COLOR_PRIMARY_TEXT

    # Cột 2: Phụ âm căng (5 từ)
    col2_left = MARGIN_LEFT + Inches(7.9)
    col2_width = Inches(3.8)

    sub_header2 = slide.shapes.add_textbox(col2_left, Inches(1.4), col2_width, Inches(0.4))
    tf_sh2 = sub_header2.text_frame
    tf_sh2.word_wrap = True
    p_sh2 = tf_sh2.paragraphs[0]
    set_p_text(p_sh2, "Nhóm 2: Phụ âm căng", font_size=Pt(20), bold=True, color=COLOR_ACCENT_2, is_korean=False)

    words_c2 = [
        ("까치", "chim ác là"),
        ("머리띠", "cài tóc"),
        ("아빠", "bố"),
        ("싸다", "rẻ"),
        ("짜다", "mặn")
    ]

    box2 = slide.shapes.add_textbox(col2_left, Inches(1.85), col2_width, Inches(4.0))
    tf2 = box2.text_frame
    tf2.word_wrap = True
    for i, (kr, vi) in enumerate(words_c2):
        p = tf2.paragraphs[0] if i == 0 else tf2.add_paragraph()
        p.line_spacing = 1.3
        p.space_after = Pt(10)
        r_kr = p.add_run()
        r_kr.text = f"{kr} "
        set_run_fonts(r_kr, is_korean=True)
        r_kr.font.size = Pt(25)
        r_kr.font.bold = True
        r_kr.font.color.rgb = COLOR_ACCENT_1
        
        r_vi = p.add_run()
        r_vi.text = f"({vi})"
        set_run_fonts(r_vi, is_korean=False)
        r_vi.font.size = Pt(19)
        r_vi.font.color.rgb = COLOR_PRIMARY_TEXT

    add_tip_box(
        slide,
        "Âm giữa từ đọc mềm hơn âm đầu: 가구 đọc [ka-gu], 아버지 đọc [a-bơ-ji]. Từ phụ âm căng cần nhấn chắc giọng.",
        top=Inches(5.95),
        height=Inches(0.95),
        label="Quy tắc phát âm"
    )


def build_slide_09(prs):
    """Slide 9: Trang bìa Buổi 2"""
    topics = [
        "11 Nguyên âm kết hợp",
        "Cách ghép khối âm tiết hoàn chỉnh",
        "Phụ âm cuối (Batchim đơn) – 7 âm đại diện"
    ]
    note = "Ôn nhanh 5 phút mặt chữ Buổi 1 trước khi vào bài mới."
    create_cover_slide(prs, 2, "Nguyên âm kết hợp, Ghép chữ & Batchim đơn", topics, note)


def build_slide_10(prs):
    """Slide 10: 11 Nguyên âm kết hợp – Nhóm 1 (4 chữ gốc ㅏ, ㅓ)"""
    slide = create_content_slide_base(
        prs,
        "4 Nguyên âm kết hợp (Nhóm âm e / ê)",
        ""
    )

    items = [
        ("ㅐ", "애", "ㅏ + ㅣ", "e / ê"),
        ("ㅔ", "에", "ㅓ + ㅣ", "ê"),
        ("ㅒ", "얘", "ㅑ + ㅣ", "ye / yê"),
        ("ㅖ", "예", "ㅕ + ㅣ", "yê")
    ]

    start_top = Inches(1.5)
    row_height = Inches(1.05)

    for i, (letter, with_ieung, formula, rom) in enumerate(items):
        y = start_top + i * row_height
        box = slide.shapes.add_textbox(MARGIN_LEFT, y, CONTENT_WIDTH, Inches(0.9))
        tf = box.text_frame
        tf.word_wrap = True
        tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
        p = tf.paragraphs[0]
        p.line_spacing = 1.2

        # Chữ cái 44pt (Malgun Gothic)
        r1 = p.add_run()
        r1.text = f"{letter}  "
        set_run_fonts(r1, is_korean=True)
        r1.font.size = Pt(44)
        r1.font.bold = True
        r1.font.color.rgb = COLOR_ACCENT_1

        # Kèm ㅇ (Malgun Gothic)
        r2 = p.add_run()
        r2.text = f"({with_ieung})   =   "
        set_run_fonts(r2, is_korean=True)
        r2.font.size = Pt(28)
        r2.font.bold = True
        r2.font.color.rgb = COLOR_ACCENT_1

        # Công thức ghép (Malgun Gothic cho chữ Hàn)
        r_f = p.add_run()
        r_f.text = f"{formula}   "
        set_run_fonts(r_f, is_korean=True)
        r_f.font.size = Pt(26)
        r_f.font.bold = True
        r_f.font.color.rgb = COLOR_COVER_ACCENT

        # Đọc là (Arial)
        r_arr = p.add_run()
        r_arr.text = "→   Đọc là:  "
        set_run_fonts(r_arr, is_korean=False)
        r_arr.font.size = Pt(21)
        r_arr.font.color.rgb = COLOR_PRIMARY_TEXT

        # Phiên âm (Arial)
        r_rom = p.add_run()
        r_rom.text = rom
        set_run_fonts(r_rom, is_korean=False)
        r_rom.font.size = Pt(26)
        r_rom.font.bold = True
        r_rom.font.color.rgb = COLOR_ACCENT_2

    add_tip_box(
        slide,
        "Trong giao tiếp tiếng Hàn hiện nay, 애 và 에 phát âm gần như giống nhau (e / ê), chỉ khác mặt chữ khi viết chính tả.",
        label="Mẹo ghi nhớ"
    )


def build_slide_11(prs):
    """Slide 11: 11 Nguyên âm kết hợp – Nhóm 2 (7 chữ gốc ㅗ, ㅜ, ㅡ)"""
    slide = create_content_slide_base(
        prs,
        "7 Nguyên âm kết hợp (Ghép với ㅗ, ㅜ, ㅡ)",
        ""
    )

    groups = [
        ("• Nhóm tròn môi (ㅗ):", [
            ("ㅘ", "와 = oa"),
            ("ㅙ", "왜 = oe"),
            ("ㅚ", "외 = uê / oe")
        ]),
        ("• Nhóm chu môi (ㅜ):", [
            ("ㅝ", "워 = uơ"),
            ("ㅞ", "웨 = uê"),
            ("ㅟ", "위 = uy")
        ]),
        ("• Nhóm ngang (ㅡ):", [
            ("ㅢ", "의 = ưi")
        ])
    ]

    start_top = Inches(1.45)
    y_cursor = start_top

    for g_title, letters in groups:
        box = slide.shapes.add_textbox(MARGIN_LEFT, y_cursor, CONTENT_WIDTH, Inches(1.2))
        tf = box.text_frame
        tf.word_wrap = True
        tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
        
        p = tf.paragraphs[0]
        p.line_spacing = 1.2
        r_title = p.add_run()
        r_title.text = g_title
        set_run_fonts(r_title, is_korean=False)
        r_title.font.size = Pt(21)
        r_title.font.bold = True
        r_title.font.color.rgb = COLOR_ACCENT_1
        p.space_after = Pt(6)

        p2 = tf.add_paragraph()
        p2.line_spacing = 1.25
        for idx, (kr_c, kr_ex) in enumerate(letters):
            r_c = p2.add_run()
            r_c.text = f"   {kr_c} "
            set_run_fonts(r_c, is_korean=True)
            r_c.font.size = Pt(36)
            r_c.font.bold = True
            r_c.font.color.rgb = COLOR_ACCENT_1

            r_ex = p2.add_run()
            r_ex.text = f"({kr_ex})"
            set_run_fonts(r_ex, is_korean=False)
            r_ex.font.size = Pt(21)
            r_ex.font.color.rgb = COLOR_PRIMARY_TEXT

            if idx < len(letters) - 1:
                r_sep = p2.add_run()
                r_sep.text = "     |  "
                set_run_fonts(r_sep, is_korean=False)
                r_sep.font.size = Pt(22)
                r_sep.font.color.rgb = COLOR_LINE

        y_cursor += Inches(1.45)

    add_tip_box(
        slide,
        "3 chữ 왜, 외, 웨 đọc gần giống nhau (uê); khi viết chú ý đúng thứ tự nét từ trái qua phải, từ trên xuống dưới.",
        top=Inches(5.95),
        height=Inches(0.95),
        label="Mẹo nhớ"
    )


def build_slide_12(prs):
    """Slide 12: Luyện đọc từ vựng Nguyên âm kết hợp (Trang 37–38)"""
    slide = create_content_slide_base(
        prs,
        "Luyện đọc từ ghép Nguyên âm kết hợp",
        "Nhắc học sinh lưu ý chữ 의사 đọc là [ưi-sa]."
    )

    words = [
        [("새", "con chim"), ("과자", "bánh quy"), ("웨이터", "người phục vụ")],
        [("얘기하다", "nói chuyện"), ("돼지", "con lợn"), ("가위", "cây kéo")],
        [("예의", "lễ nghĩa"), ("더워요", "nóng"), ("의사", "bác sĩ")]
    ]

    col_width = Inches(3.8)
    gap = Inches(0.16)

    for col_idx in range(3):
        col_left = MARGIN_LEFT + col_idx * (col_width + gap)
        box = slide.shapes.add_textbox(col_left, Inches(1.6), col_width, Inches(4.1))
        tf = box.text_frame
        tf.word_wrap = True
        tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0

        for r_idx, (kr, vi) in enumerate(words[col_idx]):
            p = tf.paragraphs[0] if r_idx == 0 else tf.add_paragraph()
            p.line_spacing = 1.3
            p.space_after = Pt(24)

            # Chữ Hàn (Malgun Gothic)
            r_kr = p.add_run()
            r_kr.text = f"•  {kr}\n"
            set_run_fonts(r_kr, is_korean=True)
            r_kr.font.size = Pt(28)
            r_kr.font.bold = True
            r_kr.font.color.rgb = COLOR_ACCENT_1

            # Nghĩa tiếng Việt (Arial)
            r_vi = p.add_run()
            r_vi.text = f"   → {vi}"
            set_run_fonts(r_vi, is_korean=False)
            r_vi.font.size = Pt(20)
            r_vi.font.color.rgb = COLOR_PRIMARY_TEXT

    add_tip_box(
        slide,
        "Từ 의사 đọc là [ưi-sa]. Khi đọc từ ghép, chú ý ghép mượt luồng hơi giữa hai nguyên âm kết hợp.",
        label="Lưu ý phát âm"
    )


def build_slide_13(prs):
    """Slide 13: Cấu trúc ghép khối âm tiết Hangeul"""
    slide = create_content_slide_base(
        prs,
        "Cấu trúc ghép chữ Hangeul thành ô vuông",
        "Phụ âm nằm dưới đáy cùng của khối chữ gọi là Batchim (phụ âm cuối)."
    )

    structures = [
        ("1. ㅇ + Nguyên âm dọc:", "아", "ㅇ + ㅏ", "Phụ âm đứng TRÁI, nguyên âm đứng PHẢI"),
        ("2. ㅇ + Nguyên âm ngang:", "오", "ㅇ + ㅗ", "Phụ âm đứng TRÊN, nguyên âm đứng DƯỚI"),
        ("3. Phụ âm + Nguyên âm:", "가, 고", "ㄱ + ㅏ ,  ㄱ + ㅗ", "Ghép phụ âm thường với nguyên âm"),
        ("4. Phụ âm + Nguyên âm + Batchim:", "간, 곰", "ㄱ + ㅏ + ㄴ ,  ㄱ + ㅗ + ㅁ", "Có phụ âm cuối nằm dưới đáy khối chữ")
    ]

    start_top = Inches(1.45)
    row_height = Inches(1.08)

    for i, (title, sample, comp, desc) in enumerate(structures):
        y = start_top + i * row_height
        box = slide.shapes.add_textbox(MARGIN_LEFT, y, CONTENT_WIDTH, Inches(0.95))
        tf = box.text_frame
        tf.word_wrap = True
        tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
        p = tf.paragraphs[0]
        p.line_spacing = 1.25

        # Tiêu đề dạng (Arial)
        r_t = p.add_run()
        r_t.text = f"{title}   "
        set_run_fonts(r_t, is_korean=False)
        r_t.font.size = Pt(21)
        r_t.font.bold = True
        r_t.font.color.rgb = COLOR_PRIMARY_TEXT

        # Chữ mẫu lớn 28pt (Malgun Gothic)
        r_s = p.add_run()
        r_s.text = f"{sample} "
        set_run_fonts(r_s, is_korean=True)
        r_s.font.size = Pt(28)
        r_s.font.bold = True
        r_s.font.color.rgb = COLOR_ACCENT_1

        # Cấu phần (Malgun Gothic cho chữ Hàn)
        r_c = p.add_run()
        r_c.text = f" ({comp})  "
        set_run_fonts(r_c, is_korean=True)
        r_c.font.size = Pt(20)
        r_c.font.bold = True
        r_c.font.color.rgb = COLOR_COVER_ACCENT

        # Giải thích (Arial)
        r_d = p.add_run()
        r_d.text = f"—  {desc}"
        set_run_fonts(r_d, is_korean=False)
        r_d.font.size = Pt(19)
        r_d.font.color.rgb = COLOR_PRIMARY_TEXT

    add_tip_box(
        slide,
        "Định nghĩa Batchim: Bất kỳ phụ âm nào nằm ở dưới đáy cùng của khối âm tiết đều được gọi là Batchim (Phụ âm cuối).",
        label="Khái niệm cốt lõi"
    )


def build_slide_14(prs):
    """Slide 14: Phụ âm cuối (Batchim đơn) – Quy về 7 âm đại diện"""
    slide = create_content_slide_base(
        prs,
        "16 Phụ âm cuối (Batchim) quy về 7 âm đọc",
        "Nhấn mạnh nhóm 7 chữ đọc thành [t] (ㄷ, ㅅ, ㅆ, ㅈ, ㅊ, ㅌ, ㅎ) vì học viên Việt Nam hay đọc thành âm cuối khác."
    )

    table_shape = slide.shapes.add_table(8, 3, MARGIN_LEFT, Inches(1.4), CONTENT_WIDTH, Inches(5.4))
    table = table_shape.table
    table.columns[0].width = Inches(3.4)
    table.columns[1].width = Inches(4.6)
    table.columns[2].width = Inches(3.733)

    headers = [
        "Chữ viết ở đáy (Batchim)",
        "Cách đọc (Khép miệng, không bật hơi)",
        "Ví dụ trong sách"
    ]

    data = [
        ("ㄱ, ㅋ, ㄲ", "[k] (như 'c' tiếng Việt)", [("부엌", " (bếp), "), ("낚시", " (câu cá)")]),
        ("ㄴ", "[n]", [("눈", " (mắt, tuyết)")]),
        ("ㄷ, ㅅ, ㅆ, ㅈ, ㅊ, ㅌ, ㅎ", "[t] (như 't' tiếng Việt)", [("숟가락", " (thìa), "), ("꽃", " (hoa), "), ("낮잠", " (ngủ trưa)")]),
        ("ㄹ", "[l] (uốn nhẹ đầu lưỡi)", [("물", " (nước)")]),
        ("ㅁ", "[m] (mím môi khép miệng)", [("밤", " (đêm)")]),
        ("ㅂ, ㅍ", "[p] (mím môi nhẹ)", [("밥", " (cơm)")]),
        ("ㅇ", "[ng]", [("방", " (phòng)")])
    ]

    # Header (Arial)
    for c_idx, h_text in enumerate(headers):
        cell = table.cell(0, c_idx)
        cell.fill.solid()
        cell.fill.fore_color.rgb = COLOR_TABLE_HEADER_BG
        set_cell_border(cell, top=(COLOR_TABLE_BORDER, 12700), bottom=(COLOR_TABLE_BORDER, 12700))
        tf = cell.text_frame
        tf.word_wrap = True
        tf.vertical_anchor = MSO_ANCHOR.MIDDLE
        p = tf.paragraphs[0]
        p.alignment = PP_ALIGN.LEFT
        set_p_text(p, h_text, font_size=Pt(19), bold=True, color=COLOR_PRIMARY_TEXT, is_korean=False)

    # Rows
    for r_idx, (b_txt, r_txt, ex_runs) in enumerate(data, start=1):
        cell0 = table.cell(r_idx, 0)
        cell1 = table.cell(r_idx, 1)
        cell2 = table.cell(r_idx, 2)

        for c in (cell0, cell1, cell2):
            c.fill.solid()
            c.fill.fore_color.rgb = COLOR_BG_CONTENT
            set_cell_border(c, bottom=(COLOR_TABLE_BORDER, 12700))

        # Col 0: Batchim (Malgun Gothic)
        tf0 = cell0.text_frame
        tf0.word_wrap = True
        tf0.vertical_anchor = MSO_ANCHOR.MIDDLE
        p0 = tf0.paragraphs[0]
        p0.alignment = PP_ALIGN.LEFT
        r0 = p0.add_run()
        r0.text = b_txt
        set_run_fonts(r0, is_korean=True)
        r0.font.size = Pt(21)
        r0.font.bold = True
        r0.font.color.rgb = COLOR_ACCENT_1

        # Col 1: Đọc (Arial)
        tf1 = cell1.text_frame
        tf1.word_wrap = True
        tf1.vertical_anchor = MSO_ANCHOR.MIDDLE
        p1 = tf1.paragraphs[0]
        p1.alignment = PP_ALIGN.LEFT
        r1 = p1.add_run()
        r1.text = r_txt
        set_run_fonts(r1, is_korean=False)
        r1.font.size = Pt(18)
        r1.font.bold = True
        r1.font.color.rgb = COLOR_ACCENT_2 if "[t]" in r_txt else COLOR_PRIMARY_TEXT

        # Col 2: Ví dụ (Tách chữ Hàn Malgun Gothic và tiếng Việt Arial)
        tf2 = cell2.text_frame
        tf2.word_wrap = True
        tf2.vertical_anchor = MSO_ANCHOR.MIDDLE
        p2 = tf2.paragraphs[0]
        p2.alignment = PP_ALIGN.LEFT
        for kr_w, vi_m in ex_runs:
            r_kr = p2.add_run()
            r_kr.text = kr_w
            set_run_fonts(r_kr, is_korean=True)
            r_kr.font.size = Pt(19)
            r_kr.font.bold = True
            r_kr.font.color.rgb = COLOR_ACCENT_1

            r_vi = p2.add_run()
            r_vi.text = vi_m
            set_run_fonts(r_vi, is_korean=False)
            r_vi.font.size = Pt(18)
            r_vi.font.color.rgb = COLOR_PRIMARY_TEXT


def build_slide_15(prs):
    """Slide 15: Trang bìa Buổi 3"""
    topics = [
        "Làm quen Phụ âm cuối kép (Batchim kép)",
        "Quy tắc nối âm",
        "Cấu trúc câu tiếng Hàn cơ bản"
    ]
    note = "Buổi chốt bảng chữ cái, giúp học sinh ghép từ thành câu hoàn chỉnh."
    create_cover_slide(prs, 3, "Batchim kép, Nối âm & Cấu trúc câu cơ bản", topics, note)


def build_slide_16(prs):
    """Slide 16: Phụ âm cuối kép (Batchim kép) – Học qua từ quen thuộc"""
    slide = create_content_slide_base(
        prs,
        "Batchim kép (2 chữ ở đáy → Chỉ đọc 1 chữ)",
        "Không yêu cầu học viên học thuộc bảng 11 batchim kép để tránh quá tải."
    )

    box = slide.shapes.add_textbox(MARGIN_LEFT, Inches(1.45), CONTENT_WIDTH, Inches(4.3))
    tf = box.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0

    p_rule = tf.paragraphs[0]
    p_rule.line_spacing = 1.3
    r_rl = p_rule.add_run()
    r_rl.text = "• Quy tắc đơn giản: "
    set_run_fonts(r_rl, is_korean=False)
    r_rl.font.size = Pt(21)
    r_rl.font.bold = True
    r_rl.font.color.rgb = COLOR_ACCENT_1

    r_rt = p_rule.add_run()
    r_rt.text = "Thấy 2 phụ âm nằm dưới đáy thì chỉ phát âm 1 âm. Gặp từ nào nhớ luôn cách đọc của từ đó.\n"
    set_run_fonts(r_rt, is_korean=False)
    r_rt.font.size = Pt(20)
    r_rt.font.color.rgb = COLOR_PRIMARY_TEXT
    p_rule.space_after = Pt(14)

    p_sub = tf.add_paragraph()
    r_sub = p_sub.add_run()
    r_sub.text = "• 5 từ vựng thường gặp trong các bài đầu:"
    set_run_fonts(r_sub, is_korean=False)
    r_sub.font.size = Pt(21)
    r_sub.font.bold = True
    r_sub.font.color.rgb = COLOR_ACCENT_1
    p_sub.space_after = Pt(10)

    vocab = [
        ("많다", "[만타]", "nhiều"),
        ("앉다", "[안따]", "ngồi"),
        ("값", "[갑]", "giá cả"),
        ("닭", "[닥]", "con gà"),
        ("여덟", "[여덜]", "số 8")
    ]

    for kr, pron, vi in vocab:
        p_v = tf.add_paragraph()
        p_v.line_spacing = 1.25
        p_v.space_after = Pt(6)

        # Chữ Hàn (Malgun Gothic)
        r_v1 = p_v.add_run()
        r_v1.text = f"   -  {kr}  "
        set_run_fonts(r_v1, is_korean=True)
        r_v1.font.size = Pt(24)
        r_v1.font.bold = True
        r_v1.font.color.rgb = COLOR_ACCENT_1

        # Mũi tên (Arial)
        r_v2 = p_v.add_run()
        r_v2.text = "→  đọc là:  "
        set_run_fonts(r_v2, is_korean=False)
        r_v2.font.size = Pt(20)
        r_v2.font.color.rgb = COLOR_PRIMARY_TEXT

        # Phát âm (Malgun Gothic cho âm Hàn)
        r_v3 = p_v.add_run()
        r_v3.text = f"{pron}  "
        set_run_fonts(r_v3, is_korean=True)
        r_v3.font.size = Pt(22)
        r_v3.font.bold = True
        r_v3.font.color.rgb = COLOR_ACCENT_2

        # Nghĩa (Arial)
        r_v4 = p_v.add_run()
        r_v4.text = f"({vi})"
        set_run_fonts(r_v4, is_korean=False)
        r_v4.font.size = Pt(19)
        r_v4.font.color.rgb = COLOR_PRIMARY_TEXT

    add_tip_box(
        slide,
        "Không cần học thuộc lòng toàn bộ bảng 11 batchim kép cùng lúc để tránh quá tải. Hãy học theo từng từ vựng quen thuộc!",
        label="Mẹo học nhẹ nhàng"
    )


def build_slide_17(prs):
    """Slide 17: Quy tắc nối âm"""
    slide = create_content_slide_base(
        prs,
        "Quy tắc nối âm: 'Đá chữ lên thay chỗ ㅇ'",
        "Vẽ mũi tên từ phụ âm cuối lên vị trí ㅇ trên bảng để học sinh dễ hình dung."
    )

    box = slide.shapes.add_textbox(MARGIN_LEFT, Inches(1.45), CONTENT_WIDTH, Inches(4.3))
    tf = box.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0

    p_f = tf.paragraphs[0]
    p_f.line_spacing = 1.3
    r_f1 = p_f.add_run()
    r_f1.text = "• Công thức cốt lõi: "
    set_run_fonts(r_f1, is_korean=False)
    r_f1.font.size = Pt(21)
    r_f1.font.bold = True
    r_f1.font.color.rgb = COLOR_ACCENT_1

    r_f2 = p_f.add_run()
    r_f2.text = "Âm trước có "
    set_run_fonts(r_f2, is_korean=False)
    r_f2.font.size = Pt(20)
    r_f2.font.color.rgb = COLOR_PRIMARY_TEXT

    r_f3 = p_f.add_run()
    r_f3.text = "Batchim"
    set_run_fonts(r_f3, is_korean=False)
    r_f3.font.size = Pt(21)
    r_f3.font.bold = True
    r_f3.font.color.rgb = COLOR_ACCENT_1

    r_f4 = p_f.add_run()
    r_f4.text = " + Âm sau bắt đầu bằng "
    set_run_fonts(r_f4, is_korean=False)
    r_f4.font.size = Pt(20)
    r_f4.font.color.rgb = COLOR_PRIMARY_TEXT

    r_f5 = p_f.add_run()
    r_f5.text = "ㅇ (âm câm)"
    set_run_fonts(r_f5, is_korean=True)
    r_f5.font.size = Pt(21)
    r_f5.font.bold = True
    r_f5.font.color.rgb = COLOR_ACCENT_1

    r_f6 = p_f.add_run()
    r_f6.text = "  →  Lấy phụ âm cuối "
    set_run_fonts(r_f6, is_korean=False)
    r_f6.font.size = Pt(20)
    r_f6.font.color.rgb = COLOR_PRIMARY_TEXT

    r_f7 = p_f.add_run()
    r_f7.text = "nối thẳng sang"
    set_run_fonts(r_f7, is_korean=False)
    r_f7.font.size = Pt(21)
    r_f7.font.bold = True
    r_f7.font.color.rgb = COLOR_ACCENT_2

    r_f8 = p_f.add_run()
    r_f8.text = " thay thế cho vị trí ㅇ."
    set_run_fonts(r_f8, is_korean=False)
    r_f8.font.size = Pt(20)
    r_f8.font.color.rgb = COLOR_PRIMARY_TEXT
    p_f.space_after = Pt(14)

    # Ví dụ Batchim đơn
    p_ex1 = tf.add_paragraph()
    r_e1_t = p_ex1.add_run()
    r_e1_t.text = "• Ví dụ Batchim đơn:"
    set_run_fonts(r_e1_t, is_korean=False)
    r_e1_t.font.size = Pt(21)
    r_e1_t.font.bold = True
    r_e1_t.font.color.rgb = COLOR_ACCENT_1
    p_ex1.space_after = Pt(6)

    single_examples = [
        ("발 + 이", "[바리]", "bàn chân"),
        ("부엌 + 에", "[부어케]", "ở nhà bếp"),
        ("달 + 이", "[다리]", "mặt trăng")
    ]
    for orig, res, vi in single_examples:
        p_item = tf.add_paragraph()
        p_item.line_spacing = 1.25
        p_item.space_after = Pt(4)
        r_it1 = p_item.add_run()
        r_it1.text = f"   -  {orig}   →   "
        set_run_fonts(r_it1, is_korean=True)
        r_it1.font.size = Pt(21)
        r_it1.font.color.rgb = COLOR_PRIMARY_TEXT

        r_it2 = p_item.add_run()
        r_it2.text = f"{res}  "
        set_run_fonts(r_it2, is_korean=True)
        r_it2.font.size = Pt(23)
        r_it2.font.bold = True
        r_it2.font.color.rgb = COLOR_ACCENT_1

        r_it3 = p_item.add_run()
        r_it3.text = f"({vi})"
        set_run_fonts(r_it3, is_korean=False)
        r_it3.font.size = Pt(19)
        r_it3.font.color.rgb = COLOR_PRIMARY_TEXT

    # Ví dụ Batchim kép
    p_ex2 = tf.add_paragraph()
    p_ex2.space_before = Pt(8)
    r_e2_t = p_ex2.add_run()
    r_e2_t.text = "• Ví dụ Batchim kép (giữ âm trước, đá âm sau sang):"
    set_run_fonts(r_e2_t, is_korean=False)
    r_e2_t.font.size = Pt(21)
    r_e2_t.font.bold = True
    r_e2_t.font.color.rgb = COLOR_ACCENT_1
    p_ex2.space_after = Pt(6)

    double_examples = [
        ("값 + 이", "[갑시]", "giá cả"),
        ("닭 + 이", "[달기]", "con gà")
    ]
    for orig, res, vi in double_examples:
        p_item = tf.add_paragraph()
        p_item.line_spacing = 1.25
        p_item.space_after = Pt(4)
        r_it1 = p_item.add_run()
        r_it1.text = f"   -  {orig}   →   "
        set_run_fonts(r_it1, is_korean=True)
        r_it1.font.size = Pt(21)
        r_it1.font.color.rgb = COLOR_PRIMARY_TEXT

        r_it2 = p_item.add_run()
        r_it2.text = f"{res}  "
        set_run_fonts(r_it2, is_korean=True)
        r_it2.font.size = Pt(23)
        r_it2.font.bold = True
        r_it2.font.color.rgb = COLOR_ACCENT_1

        r_it3 = p_item.add_run()
        r_it3.text = f"({vi})"
        set_run_fonts(r_it3, is_korean=False)
        r_it3.font.size = Pt(19)
        r_it3.font.color.rgb = COLOR_PRIMARY_TEXT

    add_tip_box(
        slide,
        "Chữ ㅇ là 'chiếc ghế trống', phụ âm cuối của âm tiết phía trước lập tức 'chạy sang ngồi vào ghế' khi phát âm!",
        label="Hình ảnh trực quan"
    )


def build_slide_18(prs):
    """Slide 18: Cấu trúc câu cơ bản trong tiếng Hàn"""
    slide = create_content_slide_base(
        prs,
        "Trật tự câu tiếng Hàn (Ngược với tiếng Việt)",
        ""
    )

    box = slide.shapes.add_textbox(MARGIN_LEFT, Inches(1.45), CONTENT_WIDTH, Inches(4.3))
    tf = box.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0

    # Đối chiếu 2 ngôn ngữ
    p_cmp = tf.paragraphs[0]
    p_cmp.line_spacing = 1.3
    r_c1 = p_cmp.add_run()
    r_c1.text = "• So sánh cấu trúc câu:\n"
    set_run_fonts(r_c1, is_korean=False)
    r_c1.font.size = Pt(21)
    r_c1.font.bold = True
    r_c1.font.color.rgb = COLOR_ACCENT_1

    p_tv = tf.add_paragraph()
    p_tv.line_spacing = 1.3
    p_tv.space_after = Pt(4)
    r_tv1 = p_tv.add_run()
    r_tv1.text = "   - Tiếng Việt (SVO):  "
    set_run_fonts(r_tv1, is_korean=False)
    r_tv1.font.size = Pt(20)
    r_tv1.font.bold = True
    r_tv1.font.color.rgb = COLOR_PRIMARY_TEXT

    r_tv2 = p_tv.add_run()
    r_tv2.text = "Chủ ngữ + "
    set_run_fonts(r_tv2, is_korean=False)
    r_tv2.font.size = Pt(20)
    r_tv2.font.color.rgb = COLOR_PRIMARY_TEXT

    r_tv3 = p_tv.add_run()
    r_tv3.text = "ĐỘNG TỪ"
    set_run_fonts(r_tv3, is_korean=False)
    r_tv3.font.size = Pt(20)
    r_tv3.font.bold = True
    r_tv3.font.color.rgb = COLOR_ACCENT_2

    r_tv4 = p_tv.add_run()
    r_tv4.text = " + Tân ngữ   (Ví dụ: Mei "
    set_run_fonts(r_tv4, is_korean=False)
    r_tv4.font.size = Pt(20)
    r_tv4.font.color.rgb = COLOR_PRIMARY_TEXT

    r_tv5 = p_tv.add_run()
    r_tv5.text = "ăn"
    set_run_fonts(r_tv5, is_korean=False)
    r_tv5.font.size = Pt(20)
    r_tv5.font.bold = True
    r_tv5.font.color.rgb = COLOR_ACCENT_2

    r_tv6 = p_tv.add_run()
    r_tv6.text = " cơm)"
    set_run_fonts(r_tv6, is_korean=False)
    r_tv6.font.size = Pt(20)
    r_tv6.font.color.rgb = COLOR_PRIMARY_TEXT

    p_th = tf.add_paragraph()
    p_th.line_spacing = 1.3
    p_th.space_after = Pt(14)
    r_th1 = p_th.add_run()
    r_th1.text = "   - Tiếng Hàn  (SOV):  "
    set_run_fonts(r_th1, is_korean=False)
    r_th1.font.size = Pt(20)
    r_th1.font.bold = True
    r_th1.font.color.rgb = COLOR_PRIMARY_TEXT

    r_th2 = p_th.add_run()
    r_th2.text = "Chủ ngữ + Tân ngữ + "
    set_run_fonts(r_th2, is_korean=False)
    r_th2.font.size = Pt(20)
    r_th2.font.color.rgb = COLOR_PRIMARY_TEXT

    r_th3 = p_th.add_run()
    r_th3.text = "ĐỘNG TỪ"
    set_run_fonts(r_th3, is_korean=False)
    r_th3.font.size = Pt(20)
    r_th3.font.bold = True
    r_th3.font.color.rgb = COLOR_ACCENT_2

    r_th4 = p_th.add_run()
    r_th4.text = "   (Ví dụ: Mei cơm "
    set_run_fonts(r_th4, is_korean=False)
    r_th4.font.size = Pt(20)
    r_th4.font.color.rgb = COLOR_PRIMARY_TEXT

    r_th5 = p_th.add_run()
    r_th5.text = "ăn"
    set_run_fonts(r_th5, is_korean=False)
    r_th5.font.size = Pt(20)
    r_th5.font.bold = True
    r_th5.font.color.rgb = COLOR_ACCENT_2

    r_th6 = p_th.add_run()
    r_th6.text = ")"
    set_run_fonts(r_th6, is_korean=False)
    r_th6.font.size = Pt(20)
    r_th6.font.color.rgb = COLOR_PRIMARY_TEXT

    # Ví dụ mẫu
    p_ex_title = tf.add_paragraph()
    r_et = p_ex_title.add_run()
    r_et.text = "• Ví dụ câu mẫu trong sách (Trang 54):"
    set_run_fonts(r_et, is_korean=False)
    r_et.font.size = Pt(21)
    r_et.font.bold = True
    r_et.font.color.rgb = COLOR_ACCENT_1
    p_ex_title.space_after = Pt(8)

    sample_sentences = [
        ("마이클이 갑니다.", "Michael đi."),
        ("메이가 밥을 먹습니다.", "Mei ăn cơm."),
        ("승희가 책을 읽습니다.", "Seung-hee đọc sách.")
    ]

    for idx, (kr_s, vi_s) in enumerate(sample_sentences, start=1):
        p_s = tf.add_paragraph()
        p_s.line_spacing = 1.3
        p_s.space_after = Pt(6)

        r_s_num = p_s.add_run()
        r_s_num.text = f"   {idx}.  "
        set_run_fonts(r_s_num, is_korean=False)
        r_s_num.font.size = Pt(21)
        r_s_num.font.bold = True
        r_s_num.font.color.rgb = COLOR_PRIMARY_TEXT

        r_s1 = p_s.add_run()
        r_s1.text = f"{kr_s}  "
        set_run_fonts(r_s1, is_korean=True)
        r_s1.font.size = Pt(23)
        r_s1.font.bold = True
        r_s1.font.color.rgb = COLOR_ACCENT_1

        r_s2 = p_s.add_run()
        r_s2.text = f"→  {vi_s}"
        set_run_fonts(r_s2, is_korean=False)
        r_s2.font.size = Pt(20)
        r_s2.font.color.rgb = COLOR_PRIMARY_TEXT

    add_tip_box(
        slide,
        "Giữa các cụm từ trong tiếng Hàn bắt buộc có dấu cách (khoảng trắng), cuối câu có dấu chấm rõ ràng.",
        label="Quy tắc viết chính tả"
    )


def build_slide_19(prs):
    """Slide 19: Làm quen 3 thì cơ bản (Trang 55)"""
    slide = create_content_slide_base(
        prs,
        "Nhận diện đuôi câu Hiện tại – Quá khứ – Tương lai",
        "Chỉ cho học sinh nhận diện mặt chữ để đọc hiểu câu mẫu cuối bài Hangeul, sẽ học cách chia chi tiết ở Chương 1."
    )

    table_shape = slide.shapes.add_table(4, 4, MARGIN_LEFT, Inches(1.5), CONTENT_WIDTH, Inches(4.2))
    table = table_shape.table
    table.columns[0].width = Inches(2.2)
    table.columns[1].width = Inches(3.5)
    table.columns[2].width = Inches(3.0)
    table.columns[3].width = Inches(3.033)

    headers = [
        "Thì",
        "Dấu hiệu nhận biết",
        "Ví dụ (가다 - đi)",
        "Ví dụ (읽다 - đọc)"
    ]

    rows_data = [
        ("Hiện tại", "-ㅂ니다 / -습니다", [("갑니다", " (đi)")]),
        ("Quá khứ", "-었- (-었습니다)", [("갔습니다", " (đã đi)")]),
        ("Tương lai", "-겠- (-겠습니다)", [("가겠습니다", " (sẽ đi)")])
    ]

    rows_data_full = [
        ("Hiện tại", "-ㅂ니다 / -습니다", [("갑니다", " (đi)")], [("읽습니다", " (đọc)")]),
        ("Quá khứ", "-었- (-었습니다)", [("갔습니다", " (đã đi)")], [("읽었습니다", " (đã đọc)")]),
        ("Tương lai", "-겠- (-겠습니다)", [("가겠습니다", " (sẽ đi)")], [("읽겠습니다", " (đã đọc)")])
    ]

    # Header (Arial)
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
    for r_idx, (t_name, t_sign, ex1_runs, ex2_runs) in enumerate(rows_data_full, start=1):
        for c_idx in range(4):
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
                set_p_text(p, t_name, font_size=Pt(19), bold=True, color=COLOR_ACCENT_1, is_korean=False)
            elif c_idx == 1:
                r_sgn = p.add_run()
                r_sgn.text = t_sign
                set_run_fonts(r_sgn, is_korean=True)
                r_sgn.font.size = Pt(19)
                r_sgn.font.bold = True
                r_sgn.font.color.rgb = COLOR_ACCENT_2
            elif c_idx == 2:
                for kr_w, vi_m in ex1_runs:
                    r_kr = p.add_run()
                    r_kr.text = kr_w
                    set_run_fonts(r_kr, is_korean=True)
                    r_kr.font.size = Pt(19)
                    r_kr.font.bold = True
                    r_kr.font.color.rgb = COLOR_ACCENT_1

                    r_vi = p.add_run()
                    r_vi.text = vi_m
                    set_run_fonts(r_vi, is_korean=False)
                    r_vi.font.size = Pt(18)
                    r_vi.font.color.rgb = COLOR_PRIMARY_TEXT
            elif c_idx == 3:
                for kr_w, vi_m in ex2_runs:
                    r_kr = p.add_run()
                    r_kr.text = kr_w
                    set_run_fonts(r_kr, is_korean=True)
                    r_kr.font.size = Pt(19)
                    r_kr.font.bold = True
                    r_kr.font.color.rgb = COLOR_ACCENT_1

                    r_vi = p.add_run()
                    r_vi.text = vi_m
                    set_run_fonts(r_vi, is_korean=False)
                    r_vi.font.size = Pt(18)
                    r_vi.font.color.rgb = COLOR_PRIMARY_TEXT

    add_tip_box(
        slide,
        "Ở giai đoạn bảng chữ cái, chỉ cần nhận diện mặt chữ đuôi câu để đọc hiểu câu ví dụ. Quy tắc chia chi tiết từng thì sẽ học ở Chương 1.",
        top=Inches(5.95),
        height=Inches(0.95),
        label="Mục tiêu học"
    )


def build_slide_20(prs):
    """Slide 20: Tổng kết Bảng chữ cái & Hướng dẫn luyện tập trên Web"""
    slide = create_content_slide_base(
        prs,
        "Hoàn thành Hangeul – Hướng dẫn luyện tập tại nhà",
        "Tổng kết toàn bộ 3 buổi Hangeul. Dặn dò học viên luyện đọc hàng ngày 15 phút với Flashcard để phản xạ tự nhiên."
    )

    box = slide.shapes.add_textbox(MARGIN_LEFT, Inches(1.45), CONTENT_WIDTH, Inches(4.3))
    tf = box.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0

    p1 = tf.paragraphs[0]
    p1.line_spacing = 1.3
    r1_title = p1.add_run()
    r1_title.text = "• Chúc mừng bạn đã hoàn thành nền tảng Bảng chữ cái Hangeul!\n"
    set_run_fonts(r1_title, is_korean=False)
    r1_title.font.size = Pt(21)
    r1_title.font.bold = True
    r1_title.font.color.rgb = COLOR_ACCENT_1

    r1_sub = p1.add_run()
    r1_sub.text = "   Đã nắm vững: "
    set_run_fonts(r1_sub, is_korean=False)
    r1_sub.font.size = Pt(20)
    r1_sub.font.color.rgb = COLOR_PRIMARY_TEXT

    r1_pts = p1.add_run()
    r1_pts.text = "21 Nguyên âm  +  19 Phụ âm  +  Quy tắc ghép chữ & Nối âm"
    set_run_fonts(r1_pts, is_korean=False)
    r1_pts.font.size = Pt(21)
    r1_pts.font.bold = True
    r1_pts.font.color.rgb = COLOR_ACCENT_2
    p1.space_after = Pt(16)

    p2 = tf.add_paragraph()
    p2.line_spacing = 1.3
    r2_title = p2.add_run()
    r2_title.text = "• Hướng dẫn bài tập về nhà:"
    set_run_fonts(r2_title, is_korean=False)
    r2_title.font.size = Pt(21)
    r2_title.font.bold = True
    r2_title.font.color.rgb = COLOR_ACCENT_1
    p2.space_after = Pt(10)

    tasks = [
        "Làm toàn bộ bài tập nghe – chọn từ trong giáo trình (Trang 23, 32, 42, 51).",
        "Quét mã QR hoặc truy cập website lớp học để luyện Flashcard nhận diện mặt chữ & phản xạ nối âm trước Buổi 4."
    ]

    for idx, t_text in enumerate(tasks, start=1):
        p_t = tf.add_paragraph()
        p_t.line_spacing = 1.3
        p_t.space_after = Pt(8)
        r_num = p_t.add_run()
        r_num.text = f"   {idx}.  "
        set_run_fonts(r_num, is_korean=False)
        r_num.font.size = Pt(20)
        r_num.font.bold = True
        r_num.font.color.rgb = COLOR_COVER_ACCENT

        r_txt = p_t.add_run()
        r_txt.text = t_text
        set_run_fonts(r_txt, is_korean=False)
        r_txt.font.size = Pt(20)
        r_txt.font.color.rgb = COLOR_PRIMARY_TEXT

    add_tip_box(
        slide,
        "Sẵn sàng cho Buổi 4: Bắt đầu Chương 1 – Làm quen các đại từ xưng hô và câu chào hỏi giao tiếp thực tế đầu tiên!",
        label="Bước chuẩn bị"
    )


# ==========================================
# DUYỆT TOÀN DIỆN VÀ ĐỒNG BỘ XML RUNS
# ==========================================

def apply_global_font_rules(prs):
    """
    Duyệt qua tất cả các slide, shape, bảng biểu để đảm bảo 100% các run:
    - Ký tự Latin/Tiếng Việt dùng Arial (<a:latin typeface="Arial"/>)
    - Ký tự tiếng Hàn dùng Malgun Gothic (<a:ea typeface="Malgun Gothic"/>)
    """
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


# ==========================================
# HÀM CHÍNH ĐIỀU PHỐI VÀ XUẤT FILE
# ==========================================

def main():
    prs = pptx.Presentation()
    prs.slide_width = SLIDE_WIDTH
    prs.slide_height = SLIDE_HEIGHT

    slide_builders = [
        build_slide_01, build_slide_02, build_slide_03, build_slide_04, build_slide_05,
        build_slide_06, build_slide_07, build_slide_08, build_slide_09, build_slide_10,
        build_slide_11, build_slide_12, build_slide_13, build_slide_14, build_slide_15,
        build_slide_16, build_slide_17, build_slide_18, build_slide_19, build_slide_20
    ]

    print(f"Bắt đầu khởi tạo {len(slide_builders)} slide...")

    for idx, builder in enumerate(slide_builders, start=1):
        builder(prs)
        print(f" - Đã tạo Slide {idx}")

    # Áp dụng đồng bộ font rules qua XML cho toàn bộ presentation
    apply_global_font_rules(prs)
    print("Đã hoàn tất kiểm tra & gắn thẻ font Arial / Malgun Gothic (a:ea) cho toàn bộ slide.")

    output_dir = "output_pptx"
    os.makedirs(output_dir, exist_ok=True)
    output_path = os.path.join(output_dir, "Bai_00_Hangeul.pptx")

    prs.save(output_path)
    print(f"\nXuất file thành công (ghi đè cập nhật font)! Đường dẫn: {output_path}")
    print(f"Tổng số slide: {len(prs.slides)}")


if __name__ == "__main__":
    main()
