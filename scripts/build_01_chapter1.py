"""
Script tạo file PowerPoint Bai_01_Chapter1.pptx từ slides_md/slide_01_chapter1.md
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
    set_p_text(p_tag, "GIÁO TRÌNH TIẾNG HÀN THỰC HÀNH 1 (TRANG 58 – 69)", font_size=Pt(16), bold=True, color=COLOR_COVER_ACCENT)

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


def add_tip_box(slide, segments, top=Inches(6.0), height=Inches(0.9), label="Mẹo nhớ", bg_color=COLOR_TIP_BG):
    """
    Thêm hộp mẹo/lưu ý duy nhất trên slide: nền nhạt (#F4EFE6 hoặc #EAF2F4), không viền.
    segments: list các tuple (text, color, bold, is_korean) hoặc chuỗi đơn.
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

    p = tf.paragraphs[0]
    p.line_spacing = 1.25
    add_styled_run(p, f"★ {label}: ", Pt(18), color=COLOR_ACCENT_2, bold=True, is_korean=False)

    if isinstance(segments, str):
        add_styled_run(p, segments, Pt(18), color=COLOR_PRIMARY_TEXT)
    else:
        for txt, col, bld, is_kr in segments:
            add_styled_run(p, txt, Pt(18), color=col, bold=bld, is_korean=is_kr)


# ==========================================
# CÁC HÀM XÂY DỰNG TỪNG SLIDE (1 -> 13)
# ==========================================

def build_slide_01(prs):
    """Slide 1: Trang bìa Buổi 4"""
    topics = [
        "Các mẫu câu chào hỏi, cảm ơn, xin lỗi",
        "Hội thoại làm quen lần đầu",
        "Ngữ pháp 1 & 2: Đuôi câu kể & câu hỏi lịch sự -(스)ㅂ니다 / -(스)ㅂ니까?"
    ]
    note = "Ôn nhanh 3 phút quy tắc nối âm và phát âm ㅂ cuối trước khi vào bài."
    create_cover_slide(
        prs,
        "CHƯƠNG 1: 안녕하십니까? (XIN CHÀO) – BUỔI 4",
        "Mẫu câu chào hỏi, đàm thoại & đuôi câu -(스)ㅂ니다 / -(스)ㅂ니까?",
        topics,
        note
    )


def build_slide_02(prs):
    """Slide 2: Mẫu câu giao tiếp – Chào hỏi & Tạm biệt (Trang 59, 64)"""
    slide = create_content_slide_base(prs, "1. Chào hỏi & Tạm biệt")

    items = [
        ("안녕하십니까?", "Xin chào", "Dùng trang trọng, cho mọi buổi trong ngày"),
        ("처음 뵙겠습니다.", "Lần đầu gặp mặt", "Rất hân hạnh được gặp"),
        ("만나서 반갑습니다.", "Rất vui được gặp bạn", ""),
        ("어서 오십시오.", "Xin mời vào / Chào mừng", ""),
        ("안녕히 가십시오.", "Tạm biệt", "Người ở lại nói với người đi về"),
        ("안녕히 계십시오.", "Tạm biệt", "Người đi về nói với người ở lại")
    ]

    box = slide.shapes.add_textbox(MARGIN_LEFT, Inches(1.45), CONTENT_WIDTH, Inches(4.35))
    tf = box.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0

    for i, (kr, vi, note) in enumerate(items):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.line_spacing = 1.3
        p.space_after = Pt(10)

        add_styled_run(p, f"•  {kr}  ", Pt(26), color=COLOR_ACCENT_1, bold=True, is_korean=True)
        add_styled_run(p, "→  ", Pt(20), color=COLOR_COVER_ACCENT, bold=True, is_korean=False)
        add_styled_run(p, vi, Pt(21), color=COLOR_PRIMARY_TEXT, bold=True, is_korean=False)
        if note:
            add_styled_run(p, f"  ({note})", Pt(18), color=COLOR_PRIMARY_TEXT, italic=True, is_korean=False)

    tip_segments = [
        ("가다", COLOR_ACCENT_1, True, True),
        (" = đi (", COLOR_PRIMARY_TEXT, False, False),
        ("가십시오", COLOR_ACCENT_1, True, True),
        (" = đi bình an);  ", COLOR_PRIMARY_TEXT, False, False),
        ("계시다", COLOR_ACCENT_1, True, True),
        (" = ở (", COLOR_PRIMARY_TEXT, False, False),
        ("계십시오", COLOR_ACCENT_1, True, True),
        (" = ở lại bình an).", COLOR_PRIMARY_TEXT, False, False)
    ]
    add_tip_box(slide, tip_segments, top=Inches(5.95), height=Inches(0.9), label="Mẹo nhớ")


def build_slide_03(prs):
    """Slide 3: Mẫu câu giao tiếp – Cảm ơn & Xin lỗi (Trang 59)"""
    slide = create_content_slide_base(
        prs,
        "2. Cảm ơn & Xin lỗi",
        "Cho cả lớp luyện phản xạ theo cặp: 1 bạn nói xin lỗi (죄송합니다), 1 bạn đáp (괜찮습니다)."
    )

    items = [
        ([("감사합니다.", True), ("  /  ", False), ("고맙습니다.", True)], "Cảm ơn bạn", "감사합니다 trang trọng hơn"),
        ([("죄송합니다.", True), ("  /  ", False), ("미안합니다.", True)], "Tôi xin lỗi", "죄송합니다 trang trọng hơn"),
        ([("괜찮습니다.", True)], "Không sao đâu", "Dùng để đáp lại lời xin lỗi")
    ]

    box = slide.shapes.add_textbox(MARGIN_LEFT, Inches(1.8), CONTENT_WIDTH, Inches(4.5))
    tf = box.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0

    for i, (kr_parts, vi, note) in enumerate(items):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.line_spacing = 1.35
        p.space_after = Pt(28)

        add_styled_run(p, "•  ", Pt(26), color=COLOR_ACCENT_1, bold=True, is_korean=False)
        for txt, is_kr in kr_parts:
            col = COLOR_ACCENT_1 if is_kr else COLOR_PRIMARY_TEXT
            add_styled_run(p, txt, Pt(30), color=col, bold=is_kr, is_korean=is_kr)

        add_styled_run(p, "\n     →  ", Pt(22), color=COLOR_COVER_ACCENT, bold=True, is_korean=False)
        add_styled_run(p, vi, Pt(22), color=COLOR_PRIMARY_TEXT, bold=True, is_korean=False)
        add_styled_run(p, f"  ({note})", Pt(19), color=COLOR_ACCENT_2 if "trang trọng" in note else COLOR_PRIMARY_TEXT, italic=True, is_korean=False)


def build_slide_04(prs):
    """Slide 4: Từ vựng bổ trợ Chương 1 (Trang 60–66)"""
    slide = create_content_slide_base(prs, "3. Từ vựng cần nhớ trong bài")

    col1_words = [
        ("저", "tôi"), ("네", "vâng"),
        ("아니요", "không"), ("학생", "học sinh"),
        ("선생님", "giáo viên"), ("친구", "bạn bè"),
        ("책", "sách"), ("책상", "bàn học"),
        ("의자", "ghế"), ("가방", "túi xách"),
        ("사전", "từ điển"), ("필통", "hộp bút")
    ]
    col2_words = [
        ("가다", "đi"), ("오다", "đến"),
        ("먹다", "ăn"), ("읽다", "đọc"),
        ("보다", "nhìn, xem"), ("쓰다", "viết"),
        ("배우다", "học"), ("공부하다", "học bài"),
        ("운동하다", "tập thể dục"), ("찾다", "tìm kiếm"),
        ("만나다", "gặp gỡ"), ("반갑다", "vui mừng")
    ]

    def render_vocab_column(left_x, header_title, words_list, header_color):
        # Header cột
        h_box = slide.shapes.add_textbox(left_x, Inches(1.45), Inches(5.6), Inches(0.45))
        tf_h = h_box.text_frame
        tf_h.word_wrap = True
        tf_h.margin_left = tf_h.margin_top = 0
        set_p_text(tf_h.paragraphs[0], header_title, font_size=Pt(21), bold=True, color=header_color)

        # 2 sub-cột bên trong để hiển thị 12 từ thật thoáng
        for sub_idx in range(2):
            sub_left = left_x + sub_idx * Inches(2.85)
            sub_words = words_list[sub_idx::2]
            v_box = slide.shapes.add_textbox(sub_left, Inches(2.0), Inches(2.75), Inches(4.7))
            tf_v = v_box.text_frame
            tf_v.word_wrap = True
            tf_v.margin_left = tf_v.margin_top = 0

            for r_idx, (kr, vi) in enumerate(sub_words):
                p = tf_v.paragraphs[0] if r_idx == 0 else tf_v.add_paragraph()
                p.line_spacing = 1.3
                p.space_after = Pt(14)
                add_styled_run(p, f"{kr}\n", Pt(23), color=COLOR_ACCENT_1, bold=True, is_korean=True)
                add_styled_run(p, f"({vi})", Pt(18), color=COLOR_PRIMARY_TEXT, is_korean=False)

    render_vocab_column(MARGIN_LEFT, "Cột 1 – Danh từ & Đại từ", col1_words, COLOR_ACCENT_1)

    # Đường kẻ dọc mảnh chia 2 cột
    v_line = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE,
        MARGIN_LEFT + Inches(5.8), Inches(1.5), Inches(0.015), Inches(5.1)
    )
    v_line.fill.solid()
    v_line.fill.fore_color.rgb = COLOR_LINE
    v_line.line.fill.background()

    render_vocab_column(MARGIN_LEFT + Inches(6.05), "Cột 2 – Động từ & Tính từ", col2_words, COLOR_ACCENT_2)


def build_slide_05(prs):
    """Slide 5: Đàm thoại mẫu – Gặp gỡ lần đầu (Trang 60)"""
    slide = create_content_slide_base(
        prs,
        "4. Đàm thoại: Làm quen",
        "Cho học sinh thay tên thật của mình vào đoạn hội thoại để chào bạn bên cạnh."
    )

    # Dùng 1 khối nền màu nhạt (không viền) cho đoạn hội thoại
    dlg_box = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE,
        MARGIN_LEFT, Inches(1.55), CONTENT_WIDTH, Inches(4.15)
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
        ("마이클:", [("안녕하십니까? 마이클 존슨입니다.", False)], "Xin chào. Tôi là Michael Johnson."),
        ("민수:", [("네, 안녕하십니까? 김민수입니다.", False)], "Vâng, xin chào. Tôi là Kim Min-su."),
        ("마이클:", [("만나서 반갑습니다.", False)], "Rất vui được gặp bạn."),
        ("민수:", [("네, 저", False), ("도", True), (" 만나서 반갑습니다.", False)], "Vâng, tôi cũng rất vui được gặp bạn.")
    ]

    for i, (speaker, kr_parts, vi) in enumerate(dialogue):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.line_spacing = 1.3
        p.space_after = Pt(14)

        add_styled_run(p, f"{speaker}  ", Pt(21), color=COLOR_ACCENT_1, bold=True, is_korean=True)
        for txt, highlight in kr_parts:
            col = COLOR_ACCENT_2 if highlight else COLOR_PRIMARY_TEXT
            add_styled_run(p, txt, Pt(22), color=col, bold=True, is_korean=True)
        add_styled_run(p, f"\n            ({vi})", Pt(18), color=COLOR_PRIMARY_TEXT, italic=True, is_korean=False)

    # Lưu ý nhỏ góc dưới đặt trực tiếp trên nền slide (không thêm hộp thứ 2)
    note_box = slide.shapes.add_textbox(MARGIN_LEFT, Inches(6.05), CONTENT_WIDTH, Inches(0.75))
    tf_n = note_box.text_frame
    tf_n.word_wrap = True
    p_n = tf_n.paragraphs[0]
    add_styled_run(p_n, "★ Lưu ý nhỏ: ", Pt(19), color=COLOR_ACCENT_2, bold=True, is_korean=False)
    add_styled_run(p_n, "Chữ ", Pt(19), color=COLOR_PRIMARY_TEXT, is_korean=False)
    add_styled_run(p_n, "도", Pt(20), color=COLOR_ACCENT_2, bold=True, is_korean=True)
    add_styled_run(p_n, " gắn sau danh từ có nghĩa là \"cũng\" (", Pt(19), color=COLOR_PRIMARY_TEXT, is_korean=False)
    add_styled_run(p_n, "저도", Pt(20), color=COLOR_ACCENT_1, bold=True, is_korean=True)
    add_styled_run(p_n, " = tôi cũng).", Pt(19), color=COLOR_PRIMARY_TEXT, is_korean=False)


def build_slide_06(prs):
    """Slide 6: Ngữ pháp 1 & 2 – Đuôi câu kể và câu hỏi lịch sự (Trang 61–62)"""
    slide = create_content_slide_base(prs, "5. Ngữ pháp: -(스)ㅂ니다 & -(스)ㅂ니까?")

    box = slide.shapes.add_textbox(MARGIN_LEFT, Inches(1.45), CONTENT_WIDTH, Inches(5.35))
    tf = box.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0

    # Giải thích
    p1 = tf.paragraphs[0]
    p1.line_spacing = 1.3
    p1.space_after = Pt(8)
    add_styled_run(p1, "• Là đuôi câu lịch sự nhất trong tiếng Hàn, gắn vào sau ", Pt(20), color=COLOR_PRIMARY_TEXT)
    add_styled_run(p1, "Động từ / Tính từ", Pt(20), color=COLOR_ACCENT_1, bold=True)
    add_styled_run(p1, " (sau khi bỏ ", Pt(20), color=COLOR_PRIMARY_TEXT)
    add_styled_run(p1, "다", Pt(21), color=COLOR_ACCENT_2, bold=True, is_korean=True)
    add_styled_run(p1, ").", Pt(20), color=COLOR_PRIMARY_TEXT)

    p2 = tf.add_paragraph()
    p2.line_spacing = 1.3
    p2.space_after = Pt(6)
    add_styled_run(p2, "• Câu kể dùng ", Pt(20), color=COLOR_PRIMARY_TEXT)
    add_styled_run(p2, "-ㅂ니다 / -습니다", Pt(21), color=COLOR_ACCENT_1, bold=True, is_korean=True)
    add_styled_run(p2, " (cuối câu có dấu chấm .).", Pt(20), color=COLOR_PRIMARY_TEXT)

    p3 = tf.add_paragraph()
    p3.line_spacing = 1.3
    p3.space_after = Pt(20)
    add_styled_run(p3, "• Câu hỏi dùng ", Pt(20), color=COLOR_PRIMARY_TEXT)
    add_styled_run(p3, "-ㅂ니까? / -습니까?", Pt(21), color=COLOR_ACCENT_1, bold=True, is_korean=True)
    add_styled_run(p3, " (cuối câu có dấu hỏi ?).", Pt(20), color=COLOR_PRIMARY_TEXT)

    # Quy tắc chia
    p_hd = tf.add_paragraph()
    p_hd.space_after = Pt(10)
    add_styled_run(p_hd, "Quy tắc chia siêu dễ nhớ:", Pt(21), color=COLOR_ACCENT_1, bold=True)

    # Trường hợp 1
    p_r1 = tf.add_paragraph()
    p_r1.line_spacing = 1.3
    p_r1.space_after = Pt(4)
    add_styled_run(p_r1, "1. Gốc từ ", Pt(20), color=COLOR_PRIMARY_TEXT, bold=True)
    add_styled_run(p_r1, "KHÔNG có", Pt(20), color=COLOR_ACCENT_2, bold=True)
    add_styled_run(p_r1, " phụ âm cuối (batchim)  →  gắn ", Pt(20), color=COLOR_PRIMARY_TEXT)
    add_styled_run(p_r1, "-ㅂ니다 / -ㅂ니까?", Pt(21), color=COLOR_ACCENT_1, bold=True, is_korean=True)

    p_ex1 = tf.add_paragraph()
    p_ex1.line_spacing = 1.3
    p_ex1.space_after = Pt(14)
    add_styled_run(p_ex1, "     Ví dụ:  ", Pt(19), color=COLOR_PRIMARY_TEXT, italic=True)
    add_styled_run(p_ex1, "가다", Pt(22), color=COLOR_ACCENT_1, bold=True, is_korean=True)
    add_styled_run(p_ex1, "  →  ", Pt(20), color=COLOR_COVER_ACCENT, bold=True)
    add_styled_run(p_ex1, "갑니다", Pt(22), color=COLOR_ACCENT_1, bold=True, is_korean=True)
    add_styled_run(p_ex1, " (đi)  /  ", Pt(19), color=COLOR_PRIMARY_TEXT)
    add_styled_run(p_ex1, "갑니까?", Pt(22), color=COLOR_ACCENT_1, bold=True, is_korean=True)
    add_styled_run(p_ex1, " (có đi không?)", Pt(19), color=COLOR_PRIMARY_TEXT)

    # Trường hợp 2
    p_r2 = tf.add_paragraph()
    p_r2.line_spacing = 1.3
    p_r2.space_after = Pt(4)
    add_styled_run(p_r2, "2. Gốc từ ", Pt(20), color=COLOR_PRIMARY_TEXT, bold=True)
    add_styled_run(p_r2, "CÓ", Pt(20), color=COLOR_ACCENT_2, bold=True)
    add_styled_run(p_r2, " phụ âm cuối (batchim)  →  gắn ", Pt(20), color=COLOR_PRIMARY_TEXT)
    add_styled_run(p_r2, "-습니다 / -습니까?", Pt(21), color=COLOR_ACCENT_1, bold=True, is_korean=True)

    p_ex2 = tf.add_paragraph()
    p_ex2.line_spacing = 1.3
    add_styled_run(p_ex2, "     Ví dụ:  ", Pt(19), color=COLOR_PRIMARY_TEXT, italic=True)
    add_styled_run(p_ex2, "먹다", Pt(22), color=COLOR_ACCENT_1, bold=True, is_korean=True)
    add_styled_run(p_ex2, "  →  ", Pt(20), color=COLOR_COVER_ACCENT, bold=True)
    add_styled_run(p_ex2, "먹습니다", Pt(22), color=COLOR_ACCENT_1, bold=True, is_korean=True)
    add_styled_run(p_ex2, " (ăn)  /  ", Pt(19), color=COLOR_PRIMARY_TEXT)
    add_styled_run(p_ex2, "먹습니까?", Pt(22), color=COLOR_ACCENT_1, bold=True, is_korean=True)
    add_styled_run(p_ex2, " (có ăn không?)", Pt(19), color=COLOR_PRIMARY_TEXT)


def build_slide_07(prs):
    """Slide 7: Luyện tập nhanh tại lớp – Chia đuôi câu"""
    slide = create_content_slide_base(
        prs,
        "Thực hành chia câu hỏi và câu trả lời",
        "Nhắc học sinh lưu ý từ 읽다 có batchim kép ㄺ nhưng khi chia với -습니다 chỉ đọc [익씀니다]."
    )

    items = [
        ("1.", "보다", "(nhìn / xem)", "봅니까?", "봅니다."),
        ("2.", "오다", "(đến)", "옵니까?", "옵니다."),
        ("3.", "공부하다", "(học bài)", "공부합니까?", "공부합니다."),
        ("4.", "찾다", "(tìm kiếm)", "찾습니까?", "찾습니다."),
        ("5.", "읽다", "(đọc)", "읽습니까?", "읽습니다.")
    ]

    box = slide.shapes.add_textbox(MARGIN_LEFT, Inches(1.55), CONTENT_WIDTH, Inches(5.1))
    tf = box.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0

    for i, (num, verb, meaning, q_form, a_form) in enumerate(items):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.line_spacing = 1.35
        p.space_after = Pt(20)

        add_styled_run(p, f"{num}  ", Pt(22), color=COLOR_PRIMARY_TEXT, bold=True, is_korean=False)
        add_styled_run(p, f"{verb} ", Pt(26), color=COLOR_ACCENT_1, bold=True, is_korean=True)
        add_styled_run(p, f"{meaning}   ", Pt(20), color=COLOR_PRIMARY_TEXT, is_korean=False)
        add_styled_run(p, "→   ", Pt(22), color=COLOR_COVER_ACCENT, bold=True, is_korean=False)
        add_styled_run(p, q_form, Pt(26), color=COLOR_ACCENT_2, bold=True, is_korean=True)
        add_styled_run(p, "  /  ", Pt(22), color=COLOR_PRIMARY_TEXT, is_korean=False)
        add_styled_run(p, a_form, Pt(26), color=COLOR_ACCENT_1, bold=True, is_korean=True)


def build_slide_08(prs):
    """Slide 8: Trang bìa Buổi 5"""
    topics = [
        "Ngữ pháp 3: Danh từ + 입니다 / 입니까?",
        "Quy tắc phát âm: Chữ ㅂ đứng trước ㄴ",
        "Văn hóa chào hỏi của người Hàn Quốc"
    ]
    note = "Kiểm tra nhanh bài cũ 5 phút bằng cách hỏi 공부합니까?, 밥을 먹습니까?."
    create_cover_slide(
        prs,
        "CHƯƠNG 1: 안녕하십니까? – BUỔI 5",
        "Mẫu câu danh từ 입니다, quy tắc phát âm & văn hóa chào hỏi",
        topics,
        note
    )


def build_slide_09(prs):
    """Slide 9: Ngữ pháp 3 – Danh từ + 입니다 / 입니까? (Trang 63)"""
    slide = create_content_slide_base(prs, "1. Ngữ pháp: Danh từ + 입니다 / 입니까?")

    box = slide.shapes.add_textbox(MARGIN_LEFT, Inches(1.45), CONTENT_WIDTH, Inches(5.4))
    tf = box.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0

    # Giải thích
    p1 = tf.paragraphs[0]
    p1.line_spacing = 1.3
    p1.space_after = Pt(6)
    add_styled_run(p1, "•  ", Pt(20), color=COLOR_ACCENT_1, bold=True)
    add_styled_run(p1, "입니다", Pt(22), color=COLOR_ACCENT_1, bold=True, is_korean=True)
    add_styled_run(p1, ": Nghĩa là ", Pt(20), color=COLOR_PRIMARY_TEXT)
    add_styled_run(p1, "\"Là...\"", Pt(20), color=COLOR_ACCENT_2, bold=True)
    add_styled_run(p1, " (dùng cho câu kể).", Pt(20), color=COLOR_PRIMARY_TEXT)

    p2 = tf.add_paragraph()
    p2.line_spacing = 1.3
    p2.space_after = Pt(6)
    add_styled_run(p2, "•  ", Pt(20), color=COLOR_ACCENT_1, bold=True)
    add_styled_run(p2, "입니까?", Pt(22), color=COLOR_ACCENT_1, bold=True, is_korean=True)
    add_styled_run(p2, ": Nghĩa là ", Pt(20), color=COLOR_PRIMARY_TEXT)
    add_styled_run(p2, "\"Có phải là... không?\"", Pt(20), color=COLOR_ACCENT_2, bold=True)
    add_styled_run(p2, " (dùng cho câu hỏi).", Pt(20), color=COLOR_PRIMARY_TEXT)

    p3 = tf.add_paragraph()
    p3.line_spacing = 1.3
    p3.space_after = Pt(20)
    add_styled_run(p3, "•  Đặc điểm: ", Pt(20), color=COLOR_ACCENT_1, bold=True)
    add_styled_run(p3, "Gắn thẳng vào sau danh từ, ", Pt(20), color=COLOR_PRIMARY_TEXT)
    add_styled_run(p3, "không cần quan tâm có batchim hay không", Pt(20), color=COLOR_ACCENT_2, bold=True)
    add_styled_run(p3, ".", Pt(20), color=COLOR_PRIMARY_TEXT)

    # Ví dụ mẫu
    p_hd = tf.add_paragraph()
    p_hd.space_after = Pt(10)
    add_styled_run(p_hd, "Ví dụ mẫu:", Pt(21), color=COLOR_ACCENT_1, bold=True)

    p_ex1 = tf.add_paragraph()
    p_ex1.line_spacing = 1.3
    p_ex1.space_after = Pt(10)
    add_styled_run(p_ex1, "•  ", Pt(20), color=COLOR_PRIMARY_TEXT)
    add_styled_run(p_ex1, "학생", Pt(23), color=COLOR_ACCENT_1, bold=True, is_korean=True)
    add_styled_run(p_ex1, " + ", Pt(20), color=COLOR_PRIMARY_TEXT)
    add_styled_run(p_ex1, "입니다", Pt(23), color=COLOR_ACCENT_1, bold=True, is_korean=True)
    add_styled_run(p_ex1, "  →  ", Pt(20), color=COLOR_COVER_ACCENT, bold=True)
    add_styled_run(p_ex1, "학생입니다.", Pt(24), color=COLOR_ACCENT_1, bold=True, is_korean=True)
    add_styled_run(p_ex1, "  (Tôi là học sinh.)", Pt(20), color=COLOR_PRIMARY_TEXT)

    p_ex2 = tf.add_paragraph()
    p_ex2.line_spacing = 1.3
    p_ex2.space_after = Pt(6)
    add_styled_run(p_ex2, "•  ", Pt(20), color=COLOR_PRIMARY_TEXT)
    add_styled_run(p_ex2, "책", Pt(23), color=COLOR_ACCENT_1, bold=True, is_korean=True)
    add_styled_run(p_ex2, " + ", Pt(20), color=COLOR_PRIMARY_TEXT)
    add_styled_run(p_ex2, "입니까?", Pt(23), color=COLOR_ACCENT_1, bold=True, is_korean=True)
    add_styled_run(p_ex2, "  →  ", Pt(20), color=COLOR_COVER_ACCENT, bold=True)
    add_styled_run(p_ex2, "책입니까?", Pt(24), color=COLOR_ACCENT_1, bold=True, is_korean=True)
    add_styled_run(p_ex2, "  (Có phải là quyển sách không?)", Pt(20), color=COLOR_PRIMARY_TEXT)

    p_ex2a = tf.add_paragraph()
    p_ex2a.line_spacing = 1.3
    p_ex2a.space_after = Pt(4)
    add_styled_run(p_ex2a, "     - Trả lời đúng:  ", Pt(19), color=COLOR_PRIMARY_TEXT)
    add_styled_run(p_ex2a, "네, 책입니다.", Pt(22), color=COLOR_ACCENT_1, bold=True, is_korean=True)
    add_styled_run(p_ex2a, "  (Vâng, là sách ạ.)", Pt(19), color=COLOR_PRIMARY_TEXT)

    p_ex2b = tf.add_paragraph()
    p_ex2b.line_spacing = 1.3
    add_styled_run(p_ex2b, "     - Trả lời sai:    ", Pt(19), color=COLOR_PRIMARY_TEXT)
    add_styled_run(p_ex2b, "아니요, 사전입니다.", Pt(22), color=COLOR_ACCENT_2, bold=True, is_korean=True)
    add_styled_run(p_ex2b, "  (Không, là từ điển ạ.)", Pt(19), color=COLOR_PRIMARY_TEXT)


def build_slide_10(prs):
    """Slide 10: Luyện tập hỏi đáp đồ vật trong lớp (Trang 63)"""
    slide = create_content_slide_base(
        prs,
        "Thực hành hỏi – đáp nhanh",
        "Kết hợp chữa nhanh Bài tập 2 (Trang 65) theo cặp đôi."
    )

    items = [
        ("책상", "(bàn học)", "책상입니까?", "네, 책상입니다.", COLOR_ACCENT_1),
        ("의자", "(ghế)", "의자입니까?", "네, 의자입니다.", COLOR_ACCENT_1),
        ("가방", "(túi xách)", "가방입니까?", "아니요, 필통입니다.", COLOR_ACCENT_2)
    ]

    box = slide.shapes.add_textbox(MARGIN_LEFT, Inches(1.7), CONTENT_WIDTH, Inches(3.9))
    tf = box.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0

    for i, (noun, meaning, q_txt, a_txt, a_col) in enumerate(items):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.line_spacing = 1.35
        p.space_after = Pt(24)

        add_styled_run(p, f"•  {noun} ", Pt(26), color=COLOR_ACCENT_1, bold=True, is_korean=True)
        add_styled_run(p, f"{meaning}  →  ", Pt(20), color=COLOR_PRIMARY_TEXT)
        add_styled_run(p, "A: ", Pt(20), color=COLOR_PRIMARY_TEXT, bold=True)
        add_styled_run(p, q_txt, Pt(24), color=COLOR_ACCENT_1, bold=True, is_korean=True)
        add_styled_run(p, "   /   B: ", Pt(20), color=COLOR_PRIMARY_TEXT, bold=True)
        add_styled_run(p, a_txt, Pt(24), color=a_col, bold=True, is_korean=True)

    add_tip_box(
        slide,
        "Giáo viên chỉ vào đồ vật thật trên lớp để học sinh tự đặt câu hỏi và trả lời theo cặp.",
        top=Inches(5.95),
        height=Inches(0.9),
        label="Gợi ý thực hành"
    )


def build_slide_11(prs):
    """Slide 11: Quy tắc phát âm – 'Bờ gặp Nờ đọc thành Mờ' (Trang 67)"""
    slide = create_content_slide_base(
        prs,
        "2. Quy tắc phát âm chuẩn",
        "Cho cả lớp đồng thanh đọc 3 lần từng từ để sửa thói quen đọc cứng thành íp-ni-tà."
    )

    # Khối công thức nổi bật (#F4EFE6, không viền)
    formula_box = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE,
        MARGIN_LEFT, Inches(1.45), CONTENT_WIDTH, Inches(0.95)
    )
    formula_box.fill.solid()
    formula_box.fill.fore_color.rgb = COLOR_TIP_BG
    formula_box.line.fill.background()

    tf_f = formula_box.text_frame
    tf_f.word_wrap = True
    tf_f.vertical_anchor = MSO_ANCHOR.MIDDLE
    tf_f.margin_left = Inches(0.3)
    p_f = tf_f.paragraphs[0]
    add_styled_run(p_f, "★ Quy tắc: ", Pt(21), color=COLOR_ACCENT_2, bold=True)
    add_styled_run(p_f, "Khi phụ âm cuối ", Pt(21), color=COLOR_PRIMARY_TEXT)
    add_styled_run(p_f, "ㅂ", Pt(24), color=COLOR_ACCENT_1, bold=True, is_korean=True)
    add_styled_run(p_f, " đứng ngay trước chữ ", Pt(21), color=COLOR_PRIMARY_TEXT)
    add_styled_run(p_f, "ㄴ", Pt(24), color=COLOR_ACCENT_1, bold=True, is_korean=True)
    add_styled_run(p_f, "  →  Chữ ", Pt(21), color=COLOR_PRIMARY_TEXT)
    add_styled_run(p_f, "ㅂ", Pt(24), color=COLOR_ACCENT_1, bold=True, is_korean=True)
    add_styled_run(p_f, " đọc biến thành ", Pt(21), color=COLOR_PRIMARY_TEXT)
    add_styled_run(p_f, "[ㅁ]", Pt(24), color=COLOR_ACCENT_2, bold=True, is_korean=True)
    add_styled_run(p_f, ".", Pt(21), color=COLOR_PRIMARY_TEXT)

    # Danh sách 6 từ chia 2 cột
    words_col1 = [
        ("입니다", "[임니다]"),
        ("학생입니다", "[학생임니다]"),
        ("갑니까?", "[감니까]")
    ]
    words_col2 = [
        ("옵니까?", "[옴니까]"),
        ("반갑습니다", "[반갑씀니다]"),
        ("괜찮습니다", "[괜찬씀니다]")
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


def build_slide_12(prs):
    """Slide 12: Tìm hiểu văn hóa – Cách chào hỏi ở Hàn Quốc (Trang 68)"""
    slide = create_content_slide_base(prs, "3. Văn hóa chào hỏi của người Hàn")

    box = slide.shapes.add_textbox(MARGIN_LEFT, Inches(1.6), CONTENT_WIDTH, Inches(5.0))
    tf = box.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0

    points = [
        ("1. Không chia buổi:", [
            (" Người Hàn dùng chung câu ", COLOR_PRIMARY_TEXT, False, False),
            ("안녕하십니까?", COLOR_ACCENT_1, True, True),
            (" cho cả buổi sáng, trưa, chiều, tối.", COLOR_PRIMARY_TEXT, False, False)
        ]),
        ("2. Cúi chào:", [
            (" Khi gặp người lớn tuổi, thầy cô, cấp trên hoặc người mới gặp lần đầu  →  ", COLOR_PRIMARY_TEXT, False, False),
            ("cúi gập người", COLOR_ACCENT_2, True, False),
            (" thể hiện sự lễ phép.", COLOR_PRIMARY_TEXT, False, False)
        ]),
        ("3. Vẫy tay:", [
            (" Khi gặp bạn bè thân thiết hoặc người nhỏ tuổi hơn  →  có thể ", COLOR_PRIMARY_TEXT, False, False),
            ("vẫy tay chào", COLOR_ACCENT_1, True, False),
            (".", COLOR_PRIMARY_TEXT, False, False)
        ])
    ]

    for i, (heading, parts) in enumerate(points):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.line_spacing = 1.35
        p.space_after = Pt(26)
        add_styled_run(p, heading, Pt(22), color=COLOR_ACCENT_1, bold=True, is_korean=False)
        for txt, col, bld, is_kr in parts:
            add_styled_run(p, txt, Pt(21), color=col, bold=bld, is_korean=is_kr)


def build_slide_13(prs):
    """Slide 13: Tổng kết Chương 1 & Bài tập trên Website"""
    slide = create_content_slide_base(prs, "Tổng kết Chương 1 – Luyện tập tại nhà")

    box = slide.shapes.add_textbox(MARGIN_LEFT, Inches(1.45), CONTENT_WIDTH, Inches(5.3))
    tf = box.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0

    # Tóm tắt 3 điểm cốt lõi
    p_hd1 = tf.paragraphs[0]
    p_hd1.space_after = Pt(10)
    add_styled_run(p_hd1, "Tóm tắt 3 điểm cốt lõi:", Pt(22), color=COLOR_ACCENT_1, bold=True)

    p1 = tf.add_paragraph()
    p1.line_spacing = 1.3
    p1.space_after = Pt(8)
    add_styled_run(p1, "•  Chào hỏi, tạm biệt (", Pt(20), color=COLOR_PRIMARY_TEXT)
    add_styled_run(p1, "안녕히 가십시오", Pt(21), color=COLOR_ACCENT_1, bold=True, is_korean=True)
    add_styled_run(p1, " vs ", Pt(20), color=COLOR_PRIMARY_TEXT)
    add_styled_run(p1, "안녕히 계십시오", Pt(21), color=COLOR_ACCENT_1, bold=True, is_korean=True)
    add_styled_run(p1, "), cảm ơn, xin lỗi.", Pt(20), color=COLOR_PRIMARY_TEXT)

    p2 = tf.add_paragraph()
    p2.line_spacing = 1.3
    p2.space_after = Pt(8)
    add_styled_run(p2, "•  Đuôi câu lịch sự: ", Pt(20), color=COLOR_PRIMARY_TEXT)
    add_styled_run(p2, "-(스)ㅂ니다 / -(스)ㅂ니까?", Pt(21), color=COLOR_ACCENT_1, bold=True, is_korean=True)
    add_styled_run(p2, " và ", Pt(20), color=COLOR_PRIMARY_TEXT)
    add_styled_run(p2, "입니다 / 입니까?", Pt(21), color=COLOR_ACCENT_1, bold=True, is_korean=True)
    add_styled_run(p2, ".", Pt(20), color=COLOR_PRIMARY_TEXT)

    p3 = tf.add_paragraph()
    p3.line_spacing = 1.3
    p3.space_after = Pt(24)
    add_styled_run(p3, "•  Phát âm: ", Pt(20), color=COLOR_PRIMARY_TEXT)
    add_styled_run(p3, "ㅂ + ㄴ", Pt(21), color=COLOR_ACCENT_2, bold=True, is_korean=True)
    add_styled_run(p3, "  →  đọc là ", Pt(20), color=COLOR_PRIMARY_TEXT)
    add_styled_run(p3, "[ㅁ]", Pt(21), color=COLOR_ACCENT_2, bold=True, is_korean=True)
    add_styled_run(p3, ".", Pt(20), color=COLOR_PRIMARY_TEXT)

    # Nhiệm vụ về nhà
    p_hd2 = tf.add_paragraph()
    p_hd2.space_after = Pt(10)
    add_styled_run(p_hd2, "Nhiệm vụ về nhà:", Pt(22), color=COLOR_ACCENT_2, bold=True)

    p_hw1 = tf.add_paragraph()
    p_hw1.line_spacing = 1.3
    p_hw1.space_after = Pt(8)
    add_styled_run(p_hw1, "1.  Hoàn thành phần ", Pt(20), color=COLOR_PRIMARY_TEXT)
    add_styled_run(p_hw1, "Tự học", Pt(20), color=COLOR_ACCENT_1, bold=True, italic=True)
    add_styled_run(p_hw1, " trong giáo trình (Trang 69).", Pt(20), color=COLOR_PRIMARY_TEXT)

    p_hw2 = tf.add_paragraph()
    p_hw2.line_spacing = 1.3
    add_styled_run(p_hw2, "2.  Quét mã QR vào Website luyện Flashcard từ vựng & làm trắc nghiệm Chương 1.", Pt(20), color=COLOR_PRIMARY_TEXT)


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
        build_slide_11, build_slide_12, build_slide_13
    ]

    print(f"Bắt đầu khởi tạo {len(slide_builders)} slide Chương 1...")
    for idx, builder in enumerate(slide_builders, start=1):
        builder(prs)
        print(f" - Đã tạo Slide {idx}")

    apply_global_font_rules(prs)

    output_dir = "output_pptx"
    os.makedirs(output_dir, exist_ok=True)
    output_path = os.path.join(output_dir, "Bai_01_Chapter1.pptx")

    prs.save(output_path)
    print(f"\nXuất file thành công! Đường dẫn: {output_path}")
    print(f"Tổng số slide: {len(prs.slides)}")


if __name__ == "__main__":
    main()
