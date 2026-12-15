"""Generate a rich, verified Korean translation drill dataset (data_08_translate_drill.json).

Combines curated core sentences with semantically constrained template generation,
automatic Hangul batchim conjugation, automatic curriculum chapter lookup, and
strict grammarId self-auditing.
"""

from __future__ import annotations

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"
WEB_DATA_DIR = ROOT / "web" / "public" / "data"

CHAPTER_FILES = [
    (1, "data_01_chapter1.json"),
    (2, "data_02_chapter2.json"),
    (3, "data_03_chapter3.json"),
    (4, "data_04_chapter4.json"),
    (5, "data_06_extension.json"),
]


def has_batchim(word: str) -> bool:
    """Return True if the last Hangul syllable of word has a final consonant (batchim)."""
    word = word.strip()
    if not word:
        return False
    ch = word[-1]
    code = ord(ch)
    if 0xAC00 <= code <= 0xD7A3:
        return (code - 0xAC00) % 28 != 0
    return False


def has_rieul_batchim(word: str) -> bool:
    """Return True if the last Hangul syllable ends in rieul (ㄹ)."""
    word = word.strip()
    if not word:
        return False
    ch = word[-1]
    code = ord(ch)
    if 0xAC00 <= code <= 0xD7A3:
        return (code - 0xAC00) % 28 == 8
    return False


def strip_rieul(stem: str) -> str:
    """Remove rieul batchim from the last syllable of a stem (for ㄹ-irregular)."""
    ch = stem[-1]
    code = ord(ch)
    if 0xAC00 <= code <= 0xD7A3 and (code - 0xAC00) % 28 == 8:
        return stem[:-1] + chr(code - 8)
    return stem


def attach_rieul_or_bieup(stem: str, rieul_ending: str, non_rieul_ending: str) -> str:
    """Attach ㅂ-type ending (-ㅂ니다/-ㅂ니까/-ㅂ시다) handling vowel/consonant/ㄹ."""
    if has_rieul_batchim(stem):
        # ㄹ drops before ㅂ: 살다 -> 삽니다
        base = strip_rieul(stem)
        ch = base[-1]
        code = ord(ch)
        return base[:-1] + chr(code + 17) + rieul_ending[1:]  # +17 adds ㅂ batchim
    if has_batchim(stem):
        return stem + non_rieul_ending
    ch = stem[-1]
    code = ord(ch)
    return stem[:-1] + chr(code + 17) + rieul_ending[1:]


def conj_s_mnida(dict_form: str) -> str:
    stem = dict_form[:-1]
    return attach_rieul_or_bieup(stem, "ㅂ니다", "습니다")


def conj_s_mnikka(dict_form: str) -> str:
    stem = dict_form[:-1]
    return attach_rieul_or_bieup(stem, "ㅂ니까?", "습니까?")


def conj_eupsida(dict_form: str) -> str:
    stem = dict_form[:-1]
    return attach_rieul_or_bieup(stem, "ㅂ시다", "읍시다")


def conj_eusipsio(dict_form: str) -> str:
    stem = dict_form[:-1]
    if has_rieul_batchim(stem):
        return strip_rieul(stem) + "십시오"
    if has_batchim(stem):
        return stem + "으십시오"
    return stem + "십시오"


def conj_eusi_mnida(dict_form: str) -> str:
    if dict_form == "자다":
        return "주무십니다"
    if dict_form == "먹다":
        return "드십니다"
    stem = dict_form[:-1]
    if has_rieul_batchim(stem):
        return strip_rieul(stem) + "십니다"
    if has_batchim(stem):
        return stem + "으십니다"
    return stem + "십니다"


def conj_eusi_mnikka(dict_form: str) -> str:
    if dict_form == "자다":
        return "주무십니까?"
    if dict_form == "먹다":
        return "드시십니까?" if False else "드십니까?"
    stem = dict_form[:-1]
    if has_rieul_batchim(stem):
        return strip_rieul(stem) + "십니까?"
    if has_batchim(stem):
        return stem + "으십니까?"
    return stem + "십니까?"


def p_eun_neun(noun: str) -> str:
    return noun + ("은" if has_batchim(noun) else "는")


def p_i_ga(noun: str) -> str:
    return noun + ("이" if has_batchim(noun) else "가")


def p_eul_reul(noun: str) -> str:
    return noun + ("을" if has_batchim(noun) else "를")


def p_wa_gwa(noun: str) -> str:
    return noun + ("과" if has_batchim(noun) else "와")


def load_curriculum_vocab() -> dict:
    """Return mapping of korean_word -> min_chapter_order (1..5)."""
    vocab_map = {}
    for order, fname in CHAPTER_FILES:
        fpath = DATA_DIR / fname
        if not fpath.exists():
            continue
        data = json.loads(fpath.read_text(encoding="utf-8"))
        for v in data.get("vocabulary", []):
            k = str(v.get("korean", "")).strip()
            if not k:
                continue
            # Clean trailing punctuation like '?' if any
            k_clean = k.rstrip("?.!")
            if k_clean not in vocab_map:
                vocab_map[k_clean] = order
    return vocab_map


def resolve_vocab_meta(words: list[tuple[str, str]], vocab_map: dict):
    """Given list of (korean_dict_form, vi_meaning), compute minVocabOrder & extraVocab."""
    max_order = 1
    extra = []
    seen_extra = set()
    for k, vi in words:
        if k in vocab_map:
            if vocab_map[k] > max_order:
                max_order = vocab_map[k]
        else:
            if k not in seen_extra:
                seen_extra.add(k)
                extra.append({"korean": k, "meaning": vi})
    return max_order, len(extra) > 0, extra


def build_generated_sentences(vocab_map: dict) -> list[dict]:
    items = []
    seen_pairs = set()

    def add_item(
        grammar_ids: list[str],
        words_used: list[tuple[str, str]],
        vietnamese: str,
        korean: str,
        explanation: str,
        alternatives: list[str] | None = None,
    ):
        key = (vietnamese.strip(), korean.strip())
        if key in seen_pairs:
            return
        seen_pairs.add(key)
        min_order, has_extra, extra = resolve_vocab_meta(words_used, vocab_map)
        items.append(
            {
                "grammarIds": sorted(set(grammar_ids)),
                "minVocabOrder": min_order,
                "hasExtraVocab": has_extra,
                "vietnamese": vietnamese.strip(),
                "korean": korean.strip(),
                "extraVocab": extra,
                "explanation": explanation.strip(),
                "alternatives": alternatives or [],
            }
        )

    # --- Semantic word pools (verified Ch1-4 + common beginner extra) ---
    subjects_plain = [
        ("저", "tôi", "Tôi"),
        ("친구", "bạn bè", "Bạn tôi"),
        ("동생", "em", "Em tôi"),
        ("형", "anh trai", "Anh trai tôi"),
        ("언니", "chị gái", "Chị gái tôi"),
    ]
    subjects_honorific = [
        ("선생님", "giáo viên", "Giáo viên"),
        ("아버지", "bố", "Bố"),
        ("어머니", "mẹ", "Mẹ"),
        ("할아버지", "ông", "Ông"),
        ("할머니", "bà", "Bà"),
    ]
    objects_read = [
        ("책", "sách", "sách"),
        ("사전", "từ điển", "từ điển"),
        ("신문", "báo", "báo"),
        ("잡지", "tạp chí", "tạp chí"),
    ]
    objects_eat = [
        ("밥", "cơm", "cơm"),
        ("빵", "bánh mì", "bánh mì"),
        ("사과", "quả táo", "táo"),
        ("김치", "kimchi", "kimchi"),
        ("비빔밥", "cơm trộn", "cơm trộn"),
    ]
    objects_drink = [
        ("커피", "cà phê", "cà phê"),
        ("차", "trà", "trà"),
        ("우유", "sữa", "sữa"),
        ("물", "nước", "nước"),
    ]
    objects_buy = objects_read[:2] + objects_eat[:3] + [("가방", "cặp sách", "cặp sách"), ("우산", "ô/dù", "ô")]
    places_study = [
        ("도서관", "thư viện", "thư viện"),
        ("학교", "trường học", "trường học"),
        ("교실", "phòng học", "phòng học"),
        ("집", "nhà", "nhà"),
    ]
    places_action = places_study + [
        ("공원", "công viên", "công viên"),
        ("카페", "quán cà phê", "quán cà phê"),
        ("식당", "nhà hàng", "nhà hàng"),
        ("마트", "siêu thị", "siêu thị"),
    ]
    places_exist = [
        ("도서관", "thư viện", "Thư viện"),
        ("은행", "ngân hàng", "Ngân hàng"),
        ("병원", "bệnh viện", "Bệnh viện"),
        ("우체국", "bưu điện", "Bưu điện"),
        ("서점", "hiệu sách", "Hiệu sách"),
        ("학교", "trường học", "Trường học"),
        ("식당", "nhà hàng", "Nhà hàng"),
    ]
    things_exist = [
        ("책", "sách", "sách"),
        ("가방", "cặp sách", "cặp sách"),
        ("사전", "từ điển", "từ điển"),
        ("의자", "ghế", "ghế"),
        ("컴퓨터", "máy tính", "máy tính"),
        ("휴대폰", "điện thoại di động", "điện thoại di động"),
    ]
    positions = [
        ("위", "trên", "ở trên"),
        ("아래", "dưới", "ở dưới"),
        ("앞", "trước", "ở trước"),
        ("뒤", "sau", "ở sau"),
        ("옆", "bên cạnh", "ở bên cạnh"),
    ]
    jobs = [
        ("학생", "học sinh", "học sinh"),
        ("선생님", "giáo viên", "giáo viên"),
        ("의사", "bác sĩ", "bác sĩ"),
        ("회사원", "nhân viên công ty", "nhân viên công ty"),
        ("요리사", "đầu bếp", "đầu bếp"),
    ]
    countries_langs = [
        ("한국", "Hàn Quốc", "Hàn Quốc", "한국어", "tiếng Hàn"),
        ("베트남", "Việt Nam", "Việt Nam", "베트남어", "tiếng Việt"),
        ("영어", "tiếng Anh", "Anh", "영어", "tiếng Anh"),
        ("일본", "Nhật Bản", "Nhật Bản", "일본어", "tiếng Nhật"),
        ("중국", "Trung Quốc", "Trung Quốc", "중국어", "tiếng Trung"),
        ("프랑스", "Pháp", "Pháp", "프랑스어", "tiếng Pháp"),
    ]

    # 1) Pure Ch1: V/A + -(스)ㅂ니다 & -(스)ㅂ니까? (no particles)
    ch1_verbs = [
        ("가다", "đi", "đi"),
        ("오다", "đến", "đến"),
        ("공부하다", "học bài", "học bài"),
        ("운동하다", "tập thể dục", "tập thể dục"),
        ("읽다", "đọc", "đọc"),
        ("먹다", "ăn", "ăn"),
        ("보다", "xem", "xem"),
        ("쓰다", "viết", "viết"),
        ("마시다", "uống", "uống"),
        ("쉬다", "nghỉ ngơi", "nghỉ ngơi"),
        ("자다", "ngủ", "ngủ"),
        ("일하다", "làm việc", "làm việc"),
        ("요리하다", "nấu ăn", "nấu ăn"),
        ("노래하다", "hát", "hát"),
        ("수영하다", "bơi", "bơi"),
    ]
    for v_kr, v_vi_dict, v_vi in ch1_verbs:
        add_item(
            ["ch1_s_mnida"],
            [(v_kr, v_vi_dict)],
            f"Tôi {v_vi}.",
            f"{conj_s_mnida(v_kr)}.",
            f"Động từ {v_kr} chia đuôi trần thuật trang trọng thành {conj_s_mnida(v_kr)}.",
        )
        add_item(
            ["ch1_s_mnikka"],
            [(v_kr, v_vi_dict)],
            f"Bạn {v_vi} phải không?",
            f"{conj_s_mnikka(v_kr)}",
            f"Động từ {v_kr} chia đuôi câu hỏi trang trọng thành {conj_s_mnikka(v_kr)}.",
        )

    # 2) Pure Ch1: N + 입니다 / 입니까?
    for n_kr, n_vi_dict, n_vi in jobs + things_exist[:4] + [("스마트폰", "điện thoại thông minh", "điện thoại thông minh"), ("자전거", "xe đạp", "xe đạp")]:
        add_item(
            ["ch1_imnida"],
            [(n_kr, n_vi_dict)],
            f"Là {n_vi}.",
            f"{n_kr}입니다.",
            f"Danh từ {n_kr} gắn trực tiếp với 입니다 để khẳng định.",
        )
        add_item(
            ["ch1_imnida"],
            [(n_kr, n_vi_dict)],
            f"Là {n_vi} phải không?",
            f"{n_kr}입니까?",
            f"Danh từ {n_kr} gắn trực tiếp với 입니까? để hỏi.",
        )

    # 3) N + 은/는 + N + 입니다 / 이/가 아닙니다
    for s_kr, s_vi_dict, s_vi in subjects_plain[:4]:
        for j_kr, j_vi_dict, j_vi in jobs:
            add_item(
                ["ch2_eun_neun", "ch1_imnida"],
                [(s_kr, s_vi_dict), (j_kr, j_vi_dict)],
                f"{s_vi} là {j_vi}.",
                f"{p_eun_neun(s_kr)} {j_kr}입니다.",
                f"Chủ đề {s_kr} gắn {'은' if has_batchim(s_kr) else '는'}, nghề nghiệp {j_kr} đi với 입니다.",
            )
            add_item(
                ["ch2_eun_neun", "ext_animnida"],
                [(s_kr, s_vi_dict), (j_kr, j_vi_dict)],
                f"{s_vi} không phải là {j_vi}.",
                f"{p_eun_neun(s_kr)} {p_i_ga(j_kr)} 아닙니다.",
                f"Phủ định danh từ dùng {j_kr}{'이' if has_batchim(j_kr) else '가'} 아닙니다.",
            )

    # 4) V/A + -(으)시- (only with honorific subjects!)
    honorific_verbs = [
        ("가다", "đi", "đi"),
        ("오다", "đến", "đến"),
        ("읽다", "đọc", "đọc"),
        ("보다", "xem", "xem"),
        ("공부하다", "học bài", "học bài"),
        ("먹다", "ăn (kính ngữ: 드시다)", "dùng bữa"),
        ("자다", "ngủ (kính ngữ: 주무시다)", "ngủ"),
        ("쉬다", "nghỉ ngơi", "nghỉ ngơi"),
    ]
    for s_kr, s_vi_dict, s_vi in subjects_honorific:
        for v_kr, v_vi_dict, v_vi in honorific_verbs[:5]:
            add_item(
                ["ch2_eusi", "ch2_eun_neun", "ch1_s_mnida"],
                [(s_kr, s_vi_dict), (v_kr, v_vi_dict)],
                f"{s_vi} {v_vi}.",
                f"{p_eun_neun(s_kr)} {conj_eusi_mnida(v_kr)}.",
                f"Dùng kính ngữ -(으)시- cho {s_kr}: {v_kr} → {conj_eusi_mnida(v_kr)}.",
            )
            add_item(
                ["ch2_eusi", "ch2_eun_neun", "ch1_s_mnikka"],
                [(s_kr, s_vi_dict), (v_kr, v_vi_dict)],
                f"{s_vi} có {v_vi} không?",
                f"{p_eun_neun(s_kr)} {conj_eusi_mnikka(v_kr)}",
                f"Câu hỏi kính ngữ cho {s_kr}: {v_kr} → {conj_eusi_mnikka(v_kr)}.",
            )
    # Minimal -(으)시- without particles
    for v_kr, v_vi_dict, v_vi in honorific_verbs[5:]:
        add_item(
            ["ch2_eusi", "ch1_s_mnida"],
            [(v_kr, v_vi_dict)],
            f"Thầy/bố mẹ {v_vi}.",
            f"{conj_eusi_mnida(v_kr)}.",
            f"Kính ngữ của {v_kr} chia trang trọng thành {conj_eusi_mnida(v_kr)}.",
        )

    # 5) V + -(으)십시오 (both minimal & with object)
    imp_verbs = [
        ("가다", "đi", "đi"),
        ("오다", "đến", "đến"),
        ("읽다", "đọc", "đọc"),
        ("쓰다", "viết", "viết"),
        ("보다", "xem", "xem"),
        ("앉다", "ngồi", "ngồi xuống"),
        ("기다리다", "đợi", "đợi một chút"),
        ("쉬다", "nghỉ ngơi", "nghỉ ngơi"),
    ]
    for v_kr, v_vi_dict, v_vi in imp_verbs:
        add_item(
            ["ch2_eusipsio"],
            [(v_kr, v_vi_dict)],
            f"Xin mời {v_vi}.",
            f"{conj_eusipsio(v_kr)}.",
            f"Động từ {v_kr} gắn {'-으십시오' if has_batchim(v_kr[:-1]) and not has_rieul_batchim(v_kr[:-1]) else '-십시오'} thành {conj_eusipsio(v_kr)}.",
        )
    for o_kr, o_vi_dict, o_vi in objects_read:
        add_item(
            ["ch2_eusipsio", "ch4_eul_reul"],
            [(o_kr, o_vi_dict), ("읽다", "đọc")],
            f"Xin hãy đọc {o_vi}.",
            f"{p_eul_reul(o_kr)} 읽으십시오.",
            f"읽다 có patchim nên gắn -으십시오 → 읽으십시오; {o_kr} đi với tân ngữ {'을' if has_batchim(o_kr) else '를'}.",
        )
    for o_kr, o_vi_dict, o_vi in objects_eat[:3]:
        add_item(
            ["ch2_eusipsio", "ch4_eul_reul"],
            [(o_kr, o_vi_dict), ("먹다", "ăn")],
            f"Xin mời ăn {o_vi}.",
            f"{p_eul_reul(o_kr)} 드십시오.",
            f"Lời mời lịch sự ăn {o_vi} dùng kính ngữ 드십시오.",
            [f"{p_eul_reul(o_kr)} 먹으십시오."],
        )

    # 6) V + -(으)ㅂ시다 (both minimal & with object)
    prop_verbs = [
        ("가다", "đi", "đi"),
        ("공부하다", "học bài", "học bài"),
        ("운동하다", "tập thể dục", "tập thể dục"),
        ("만나다", "gặp gỡ", "gặp nhau"),
        ("먹다", "ăn", "ăn"),
        ("읽다", "đọc", "đọc"),
        ("쉬다", "nghỉ ngơi", "nghỉ ngơi"),
    ]
    for v_kr, v_vi_dict, v_vi in prop_verbs:
        add_item(
            ["ch3_eupsida"],
            [(v_kr, v_vi_dict)],
            f"Chúng ta cùng {v_vi} nhé.",
            f"같이 {conj_eupsida(v_kr)}.",
            f"Động từ {v_kr} chia rủ rê thành {conj_eupsida(v_kr)}.",
            [f"우리 같이 {conj_eupsida(v_kr)}."],
        )
    for d_kr, d_vi_dict, d_vi in objects_drink:
        add_item(
            ["ch3_eupsida", "ch4_eul_reul"],
            [(d_kr, d_vi_dict), ("마시다", "uống")],
            f"Chúng ta cùng uống {d_vi} nhé.",
            f"{p_eul_reul(d_kr)} 마십시다.",
            f"마시다 không có patchim nên gắn -ㅂ시다 → 마십시다.",
            [f"같이 {p_eul_reul(d_kr)} 마십시다."],
        )
    for e_kr, e_vi_dict, e_vi in objects_eat[:4]:
        add_item(
            ["ch3_eupsida", "ch4_eul_reul"],
            [(e_kr, e_vi_dict), ("먹다", "ăn")],
            f"Chúng ta cùng ăn {e_vi} nhé.",
            f"{p_eul_reul(e_kr)} 먹읍시다.",
            f"먹다 có patchim ㄱ nên gắn -읍시다 → 먹읍시다.",
        )

    # 7) N(nơi chốn) + 에 있다 / 없다 & N + 이/가
    for p_kr, p_vi_dict, p_vi in places_exist[:5]:
        for t_kr, t_vi_dict, t_vi in things_exist[:4]:
            add_item(
                ["ch3_e_itda", "ch3_i_ga"],
                [(p_kr, p_vi_dict), (t_kr, t_vi_dict)],
                f"Ở {p_vi.lower()} có {t_vi}.",
                f"{p_kr}에 {p_i_ga(t_kr)} 있습니다.",
                f"Nơi chốn {p_kr} gắn 에, chủ ngữ {t_kr} gắn {'이' if has_batchim(t_kr) else '가'} + 있습니다.",
            )
            add_item(
                ["ch3_e_itda", "ch3_i_ga"],
                [(p_kr, p_vi_dict), (t_kr, t_vi_dict)],
                f"Ở {p_vi.lower()} không có {t_vi}.",
                f"{p_kr}에 {p_i_ga(t_kr)} 없습니다.",
                f"Không tồn tại ở địa điểm dùng {p_kr}에 ... 없습니다.",
            )
    for pos_kr, pos_vi_dict, pos_vi in positions[:4]:
        for t_kr, t_vi_dict, t_vi in things_exist[:3]:
            add_item(
                ["ch3_e_itda", "ch3_i_ga"],
                [("책상", "bàn học"), (pos_kr, pos_vi_dict), (t_kr, t_vi_dict)],
                f"Có {t_vi} {pos_vi} bàn học.",
                f"책상 {pos_kr}에 {p_i_ga(t_kr)} 있습니다.",
                f"Vị trí 책상 {pos_kr} (phía {pos_vi_dict} bàn) gắn 에 + 있습니다.",
            )
    for p_kr, p_vi_dict, p_vi in places_exist:
        add_item(
            ["ch3_e_itda", "ch3_i_ga"],
            [(p_kr, p_vi_dict), ("여기", "ở đây")],
            f"{p_vi} ở đây.",
            f"{p_i_ga(p_kr)} 여기에 있습니다.",
            f"{p_kr} gắn {'이' if has_batchim(p_kr) else '가'}, vị trí 여기 gắn 에 있습니다.",
        )

    # 8) N + 을/를 & N(nơi chốn) + 에서
    for s_kr, s_vi_dict, s_vi in subjects_plain[:3]:
        for o_kr, o_vi_dict, o_vi in objects_read:
            add_item(
                ["ch2_eun_neun", "ch4_eul_reul", "ch1_s_mnida"],
                [(s_kr, s_vi_dict), (o_kr, o_vi_dict), ("읽다", "đọc")],
                f"{s_vi} đọc {o_vi}.",
                f"{p_eun_neun(s_kr)} {p_eul_reul(o_kr)} 읽습니다.",
                f"Tân ngữ {o_kr} gắn {'을' if has_batchim(o_kr) else '를'}, động từ 읽다 chia 읽습니다.",
            )
        for o_kr, o_vi_dict, o_vi in objects_drink:
            add_item(
                ["ch2_eun_neun", "ch4_eul_reul", "ch1_s_mnida"],
                [(s_kr, s_vi_dict), (o_kr, o_vi_dict), ("마시다", "uống")],
                f"{s_vi} uống {o_vi}.",
                f"{p_eun_neun(s_kr)} {p_eul_reul(o_kr)} 마십니다.",
                f"Tân ngữ {o_kr} gắn {'을' if has_batchim(o_kr) else '를'}, 마시다 chia 마십니다.",
            )
    for p_kr, p_vi_dict, p_vi in places_study:
        for o_kr, o_vi_dict, o_vi in objects_read[:2]:
            add_item(
                ["ch4_eseo", "ch4_eul_reul", "ch1_s_mnida"],
                [(p_kr, p_vi_dict), (o_kr, o_vi_dict), ("읽다", "đọc")],
                f"Đọc {o_vi} ở {p_vi}.",
                f"{p_kr}에서 {p_eul_reul(o_kr)} 읽습니다.",
                f"Địa điểm diễn ra hành động đọc {o_vi} phải dùng {p_kr}에서.",
            )
    for p_kr, p_vi_dict, p_vi in places_action[4:]:
        for o_kr, o_vi_dict, o_vi in objects_buy[:4]:
            if p_kr == "공원":
                continue
            add_item(
                ["ch2_eun_neun", "ch4_eseo", "ch4_eul_reul", "ch1_s_mnida"],
                [("저", "tôi"), (p_kr, p_vi_dict), (o_kr, o_vi_dict), ("사다", "mua")],
                f"Tôi mua {o_vi} ở {p_vi}.",
                f"저는 {p_kr}에서 {p_eul_reul(o_kr)} 삽니다.",
                f"{p_kr} là nơi diễn ra hành động mua nên dùng 에서.",
            )

    # 9) 누구, 어디, 무엇
    wh_items = [
        (["ch4_wh", "ch3_i_ga", "ch1_imnida"], [("이분", "vị này"), ("누구", "ai")], "Vị này là ai vậy?", "이분이 누구입니까?", "Hỏi người một cách kính trọng dùng 이분이 누구입니까?."),
        (["ch4_wh", "ch2_eun_neun", "ch1_imnida"], [("그 사람", "người đó"), ("누구", "ai")], "Người đó là ai vậy?", "그 사람은 누구입니까?", "누구 + 입니까? dùng để hỏi 'là ai?'."),
        (["ch4_wh", "ch4_eul_reul", "ch1_s_mnikka"], [("누구", "ai"), ("만나다", "gặp gỡ")], "Bạn gặp ai vậy?", "누구를 만납니까?", "누구 là tân ngữ nên gắn 를 → 누구를 만납니까?."),
        (["ch4_wh", "ch1_s_mnikka"], [("어디", "ở đâu"), ("가다", "đi")], "Bạn đi đâu vậy?", "어디에 갑니까?", "어디 (ở đâu) + 에 갑니까?.", ["어디 갑니까?"]),
        (["ch4_wh", "ch3_i_ga", "ch3_e_itda"], [("도서관", "thư viện"), ("어디", "ở đâu")], "Thư viện ở đâu vậy?", "도서관이 어디에 있습니까?", "Hỏi vị trí địa điểm dùng 어디에 있습니까?."),
        (["ch4_wh", "ch3_i_ga", "ch3_e_itda"], [("화장실", "nhà vệ sinh"), ("어디", "ở đâu")], "Nhà vệ sinh ở đâu vậy?", "화장실이 어디에 있습니까?", "화장실 có patchim nên gắn 이 + 어디에 있습니까?."),
        (["ch4_wh", "ch4_eul_reul", "ch1_s_mnikka"], [("무엇", "cái gì"), ("읽다", "đọc")], "Bạn đọc cái gì vậy?", "무엇을 읽습니까?", "무엇 có patchim ㅅ nên gắn 을 → 무엇을 읽습니까?.", ["뭐 읽습니까?"]),
        (["ch4_wh", "ch4_eul_reul", "ch1_s_mnikka"], [("무엇", "cái gì"), ("마시다", "uống")], "Bạn uống gì vậy?", "무엇을 마십니까?", "무엇을 + 마십니까? để hỏi uống món gì.", ["뭐 마십니까?"]),
        (["ch4_wh", "ch2_eun_neun", "ch1_imnida"], [("이것", "cái này"), ("무엇", "cái gì")], "Cái này là cái gì vậy?", "이것은 무엇입니까?", "Hỏi tên đồ vật dùng 이것은 무엇입니까?."),
    ]
    for g_ids, w_used, vi, kr, exp, *alts in wh_items:
        add_item(g_ids, w_used, vi, kr, exp, alts[0] if alts else [])

    # 10) Extension: 안 + V/A
    an_short_verbs = [
        ("가다", "đi", "đi"),
        ("오다", "đến", "đến"),
        ("먹다", "ăn", "ăn"),
        ("읽다", "đọc", "đọc"),
        ("보다", "xem", "xem"),
        ("마시다", "uống", "uống"),
        ("자다", "ngủ", "ngủ"),
    ]
    for v_kr, v_vi_dict, v_vi in an_short_verbs:
        add_item(
            ["ext_an", "ch1_s_mnida"],
            [(v_kr, v_vi_dict)],
            f"Tôi không {v_vi}.",
            f"안 {conj_s_mnida(v_kr)}.",
            f"Đặt 안 ngay trước động từ ngắn {v_kr} → 안 {conj_s_mnida(v_kr)}.",
            [f"저는 안 {conj_s_mnida(v_kr)}."],
        )
        add_item(
            ["ext_an", "ch1_s_mnikka"],
            [(v_kr, v_vi_dict)],
            f"Bạn không {v_vi} à?",
            f"안 {conj_s_mnikka(v_kr)}",
            f"Câu hỏi phủ định ngắn dùng 안 + {conj_s_mnikka(v_kr)}.",
        )
    # 안 with N+하다
    for n_kr, h_kr, h_vi_dict, h_vi in [
        ("공부", "공부하다", "học bài", "học bài"),
        ("운동", "운동하다", "tập thể dục", "tập thể dục"),
        ("일", "일하다", "làm việc", "làm việc"),
    ]:
        add_item(
            ["ext_an", "ch2_eun_neun", "ch4_eul_reul", "ch1_s_mnida"],
            [("저", "tôi"), (h_kr, h_vi_dict)],
            f"Tôi không {h_vi}.",
            f"저는 {p_eul_reul(n_kr)} 안 합니다.",
            f"Với động từ dạng N+하다 ({h_kr}), đặt 안 vào giữa {n_kr} và 합니다.",
            [f"{n_kr} 안 합니다."],
        )

    # 11) Extension: N + 와/과
    pairs_wg = [
        ("책", "sách", "sách", "사전", "từ điển", "từ điển"),
        ("가방", "cặp sách", "cặp sách", "필통", "hộp bút", "hộp bút"),
        ("커피", "cà phê", "cà phê", "우유", "sữa", "sữa"),
        ("빵", "bánh mì", "bánh mì", "사과", "quả táo", "táo"),
        ("친구", "bạn bè", "bạn bè", "동생", "em", "em"),
        ("한국어", "tiếng Hàn", "tiếng Hàn", "베트남어", "tiếng Việt", "tiếng Việt"),
    ]
    for a_kr, a_d, a_vi, b_kr, b_d, b_vi in pairs_wg:
        add_item(
            ["ext_wagwa", "ch3_i_ga", "ch1_s_mnida"],
            [(a_kr, a_d), (b_kr, b_d)],
            f"Có {a_vi} và {b_vi}.",
            f"{p_wa_gwa(a_kr)} {p_i_ga(b_kr)} 있습니다.",
            f"{a_kr} {'có' if has_batchim(a_kr) else 'không có'} patchim nên nối bằng {'과' if has_batchim(a_kr) else '와'}.",
        )
    for d1_kr, d1_d, d1_vi, d2_kr, d2_d, d2_vi in pairs_wg[2:4]:
        add_item(
            ["ext_wagwa", "ch2_eun_neun", "ch4_eul_reul", "ch1_s_mnida"],
            [("저", "tôi"), (d1_kr, d1_d), (d2_kr, d2_d), ("사다", "mua")],
            f"Tôi mua {d1_vi} và {d2_vi}.",
            f"저는 {p_wa_gwa(d1_kr)} {p_eul_reul(d2_kr)} 삽니다.",
            f"Nối hai danh từ bằng {'과' if has_batchim(d1_kr) else '와'}.",
        )

    # 12) Extension: N + 도
    for j_kr, j_vi_dict, j_vi in jobs[:4]:
        add_item(
            ["ext_do", "ch1_imnida"],
            [("저", "tôi"), (j_kr, j_vi_dict)],
            f"Tôi cũng là {j_vi}.",
            f"저도 {j_kr}입니다.",
            f"Trợ từ 도 (cũng) gắn trực tiếp sau 저 thay cho 는.",
        )
    for s_kr, s_vi_dict, s_vi in subjects_plain[1:4]:
        for d_kr, d_d, d_vi in objects_drink[:2]:
            add_item(
                ["ext_do", "ch4_eul_reul", "ch1_s_mnida"],
                [(s_kr, s_vi_dict), (d_kr, d_d), ("마시다", "uống")],
                f"{s_vi} cũng uống {d_vi}.",
                f"{s_kr}도 {p_eul_reul(d_kr)} 마십니다.",
                f"도 (cũng) thay thế cho trợ từ chủ ngữ 이/가 hoặc 은/는.",
            )

    # 13) Extension: N + 의 & 누구 + Danh từ
    for owner_kr, owner_d, owner_vi in [("친구", "bạn bè", "bạn bè"), ("선생님", "giáo viên", "giáo viên"), ("남동생", "em trai", "em trai"), ("언니", "chị gái", "chị gái")]:
        for obj_kr, obj_d, obj_vi in things_exist[:4]:
            add_item(
                ["ext_ui", "ch2_eun_neun", "ch1_imnida"],
                [("이것", "cái này"), (owner_kr, owner_d), (obj_kr, obj_d)],
                f"Đây là {obj_vi} của {owner_vi}.",
                f"이것은 {owner_kr}의 {obj_kr}입니다.",
                f"Sở hữu cách: {owner_kr} + 의 + {obj_kr} ({obj_vi} của {owner_vi}).",
            )
    for obj_kr, obj_d, obj_vi in things_exist[:5]:
        add_item(
            ["ext_nugu_n", "ch2_eun_neun", "ch1_imnida"],
            [("이것", "cái này"), ("누구", "ai"), (obj_kr, obj_d)],
            f"Đây là {obj_vi} của ai vậy?",
            f"이것은 누구 {obj_kr}입니까?",
            f"누구 + {obj_kr} dùng để hỏi trực tiếp '{obj_vi} của ai'.",
            [f"이것은 누구의 {obj_kr}입니까?"],
        )

    # 14) Extension: 그리고 / 하지만
    connectors = [
        (["ext_geurigo_hajiman", "ch2_eun_neun", "ch4_eul_reul", "ch1_s_mnida"], [("저", "tôi"), ("밥", "cơm"), ("먹다", "ăn"), ("차", "trà"), ("마시다", "uống")], "Tôi ăn cơm. Và tôi uống trà.", "저는 밥을 먹습니다. 그리고 차를 마십니다.", "그리고 nối hai hành động tiếp nối nhau."),
        (["ext_geurigo_hajiman", "ch2_eun_neun", "ch4_eul_reul", "ch1_s_mnida"], [("저", "tôi"), ("책", "sách"), ("읽다", "đọc"), ("공부하다", "học bài")], "Tôi đọc sách. Và tôi học bài.", "저는 책을 읽습니다. 그리고 공부합니다.", "그리고 nghĩa là 'Và / Sau đó'."),
        (["ext_geurigo_hajiman", "ch3_i_ga", "ch1_s_mnida"], [("학교", "trường học"), ("넓다", "rộng"), ("도서관", "thư viện"), ("작다", "nhỏ")], "Trường học rộng. Nhưng thư viện nhỏ.", "학교가 넓습니다. 하지만 도서관이 작습니다.", "하지만 dùng để nối hai vế tương phản (rộng – nhỏ)."),
        (["ext_geurigo_hajiman", "ch2_eun_neun", "ch4_eul_reul", "ext_an", "ch1_s_mnida"], [("저", "tôi"), ("커피", "cà phê"), ("좋아하다", "thích"), ("마시다", "uống")], "Tôi thích cà phê. Nhưng tôi không uống cà phê.", "저는 커피를 좋아합니다. 하지만 커피를 안 마십니다.", "하지만 (nhưng) nối hai ý trái ngược."),
        (["ext_geurigo_hajiman", "ch2_eun_neun", "ch1_imnida", "ext_do"], [("저", "tôi"), ("학생", "học sinh"), ("친구", "bạn bè")], "Tôi là học sinh. Và bạn tôi cũng là học sinh.", "저는 학생입니다. 그리고 제 친구도 학생입니다.", "그리고 nối hai câu giới thiệu bổ sung cho nhau."),
        (["ext_geurigo_hajiman", "ch2_eun_neun", "ch1_imnida", "ext_animnida"], [("저", "tôi"), ("베트남", "Việt Nam"), ("사람", "người"), ("선생님", "giáo viên"), ("한국", "Hàn Quốc")], "Tôi là người Việt Nam. Nhưng giáo viên là người Hàn Quốc.", "저는 베트남 사람입니다. 하지만 선생님은 한국 사람입니다.", "하지만 (nhưng) tạo đối chiếu giữa hai chủ ngữ."),
    ]
    for g_ids, w_used, vi, kr, exp in connectors:
        add_item(g_ids, w_used, vi, kr, exp)

    # 15) Extension: Tên nước + 어
    for c_kr, c_d, c_vi, l_kr, l_vi in countries_langs:
        add_item(
            ["ext_lang", "ch2_eun_neun", "ch4_eul_reul", "ch1_s_mnida"],
            [("저", "tôi"), (c_kr, c_d), ("배우다", "học")],
            f"Tôi học {l_vi}.",
            f"저는 {p_eul_reul(l_kr)} 배웁니다.",
            f"Tên nước + 어 tạo thành tên ngôn ngữ: {l_kr} ({l_vi}).",
        )
        add_item(
            ["ext_lang", "ch4_eul_reul", "ch1_s_mnikka"],
            [(c_kr, c_d), ("공부하다", "học bài")],
            f"Bạn học {l_vi} phải không?",
            f"{p_eul_reul(l_kr)} 공부합니까?",
            f"{l_kr} không có patchim nên dùng tân ngữ 를.",
        )

    return items


def self_audit(sentences: list[dict]) -> None:
    """Strictly verify every sentence has accurate grammarIds and no duplicates."""
    seen = set()
    for s in sentences:
        k = s["korean"]
        g = set(s["grammarIds"])
        assert g, f"Empty grammarIds on {s['id']}"
        pair = (s["vietnamese"], k)
        assert pair not in seen, f"Duplicate sentence: {pair}"
        seen.add(pair)

        if re.search(r"(은|는)(\s|$)", k):
            assert "ch2_eun_neun" in g, f"Missing ch2_eun_neun in {s['id']}: {k}"
        if re.search(r"(을|를)(\s|$)", k):
            assert "ch4_eul_reul" in g, f"Missing ch4_eul_reul in {s['id']}: {k}"
        if re.search(r"에서(\s|$)", k):
            assert "ch4_eseo" in g, f"Missing ch4_eseo in {s['id']}: {k}"
        k_no_gachi = k.replace("같이 ", "")
        if re.search(r"[가-힣](이|가)\s", k_no_gachi) and "아닙니다" not in k:
            assert "ch3_i_ga" in g, f"Missing ch3_i_ga in {s['id']}: {k}"
        if "안 " in k:
            assert "ext_an" in g, f"Missing ext_an in {s['id']}: {k}"
        if "저는" in k:
            assert "ch2_eusi" not in g, f"Honorific -(으)시- cannot be used with 저는: {s['id']}"


def main():
    existing_path = DATA_DIR / "data_08_translate_drill.json"
    existing_data = json.loads(existing_path.read_text(encoding="utf-8"))
    grammars = existing_data["grammars"]

    vocab_map = load_curriculum_vocab()
    generated = build_generated_sentences(vocab_map)

    # Assign clean sequential IDs
    for idx, item in enumerate(generated, start=1):
        item["id"] = f"td_{idx:03d}"

    self_audit(generated)

    output = {
        "grammars": grammars,
        "sentences": generated,
    }

    text = json.dumps(output, ensure_ascii=False, indent=2) + "\n"
    (DATA_DIR / "data_08_translate_drill.json").write_text(text, encoding="utf-8")
    (WEB_DATA_DIR / "data_08_translate_drill.json").write_text(text, encoding="utf-8")

    print(f"Generated {len(generated)} verified sentences across {len(grammars)} grammars!")
    for g in grammars:
        cnt = sum(1 for s in generated if g["id"] in s["grammarIds"])
        print(f"  {g['id']:<20} -> {cnt} sentences")


if __name__ == "__main__":
    main()
