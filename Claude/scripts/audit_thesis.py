#!/usr/bin/env python3
"""
Kiểm định và chuẩn hóa bố cục đồ án tốt nghiệp PTIT (.docx / PDF).
Chạy:
  python audit_thesis.py bao-cao.docx
  python audit_thesis.py bao-cao.docx --export-pdf --fix-layout
"""

import argparse
from collections import Counter
import os
import re
import shutil
import subprocess
import sys
import zipfile
import lxml.etree as ET

W_NS = 'http://schemas.openxmlformats.org/wordprocessingml/2006/main'
WP_NS = 'http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing'
A_NS = 'http://schemas.openxmlformats.org/drawingml/2006/main'
M_NS = 'http://schemas.openxmlformats.org/officeDocument/2006/math'
NS = {'w': W_NS, 'wp': WP_NS, 'a': A_NS, 'm': M_NS}
EMU_PER_CM = 360000.0

TABLE_HEADER_UNITS = {
    '%', 'dbm', 'db', 'ms', 'us', 'μs', 's', 'hz', 'khz', 'mhz', 'ghz',
    'b', 'kb', 'mb', 'gb', 'byte', 'bytes', 'bit', 'bps', 'kbps', 'mbps',
    'mw', 'w', 'v', 'mv', 'a', 'ma', 'm', 'cm', 'mm', 'km',
    '°c', 'c', 'px', 'fps', 'flops', 'kflops',
}

NON_ACRONYM_ENTRIES = {
    'z-score', 'flatbuffer', 'softmax', 'relu', 'tinyml', 'edge ai',
    'dropout', 'batchnorm', 'sigmoid', 'tanh',
}

RISKY_TERMS = [
    (r'\bngoại tuyến\b', 'Dùng "trên tập dữ liệu đã thu thập" / "trên nhật ký thực nghiệm" thay cho "ngoại tuyến"'),
    (r'độ chính xác số học tuyệt đối', 'Đổi thành "độ chính xác số học của định dạng dấu phẩy động 32 bit"'),
    (r'nghiệm thu kết quả', 'Đổi thành "đánh giá kết quả thực nghiệm"'),
    (r'triệt tiêu hoàn toàn', 'Tránh khẳng định tuyệt đối; diễn đạt gắn điều kiện thực nghiệm'),
    (r'cảm biến sóng mang', 'Sai thuật ngữ CSMA/CA: dùng "cảm nhận sóng mang"'),
    (r'độ rộng băng thông', 'Lặp nghĩa: dùng "băng thông kênh" hoặc "độ rộng băng tần"'),
    (r'công suất thu âm hàng trăm\s*dBm', 'Sai thuật ngữ: dùng "cường độ tín hiệu thu (RSSI)"'),
    (r'các kênh tần số con', 'Dùng "các kênh tần số" nếu mô hình không chia kênh con'),
    (r'nạp lại thanh ghi thu phát', 'Đổi thành "cấu hình lại bộ thu phát khi chuyển kênh"'),
    (r'NP[-–]đầy đủ', 'Kiểm tra lại: bài toán tối ưu thường là "NP-khó", dạng quyết định mới là "NP-đầy đủ"'),
    (r'đối chứng công bằng', 'Nếu mốc biết trước dữ liệu, đổi thành "để lập mốc so sánh"'),
    (r'không bỏ lỡ gói', 'Tránh khẳng định mạnh khi chưa chứng minh; dùng "hỗ trợ thu đa kênh"'),
    (r'cường độ\s+RSSI', 'Tránh lặp: dùng "chỉ số RSSI" hoặc "cường độ tín hiệu thu RSSI"'),
    (r'mạng hồi tiếp có cổng', 'GRU là "đơn vị hồi tiếp có cổng"'),
]


def get_text(el):
    return ''.join(t.text or '' for t in el.findall('.//w:t', NS))


def get_prose_with_math_ctx(el):
    """Return prose text excluding m:oMath subtrees, keeping short identifier tokens as context."""
    out = []

    def walk(n):
        if n.tag in (f'{{{M_NS}}}oMath', f'{{{M_NS}}}oMathPara'):
            mtxt = ''.join(mt.text or '' for mt in n.findall('.//m:t', NS)).strip()
            if re.fullmatch(r'[A-Za-z0-9]{2,10}', mtxt):
                out.append(mtxt)
            else:
                out.append(' ')
            return
        if n.tag == f'{{{W_NS}}}t' and n.text:
            out.append(n.text)
        for ch in n:
            walk(ch)

    walk(el)
    return ''.join(out)


def get_style(p):
    ps = p.find('w:pPr/w:pStyle', NS)
    return ps.get(f'{{{W_NS}}}val') if ps is not None else ''


def is_equation_ref(inner):
    return bool(re.fullmatch(r'\d+(?:\.\d+)*', inner.strip()))


def is_subfig_label(inner):
    return bool(re.fullmatch(r'[a-zA-Z0-9]', inner.strip()))


def analyze_parens(text, seen_acronyms, is_table_header=False):
    """Return list of non-compliant parenthetical snippets inside text."""
    issues = []
    for m in re.finditer(r'\(([^()]{1,140})\)', text):
        inner = m.group(1).strip()
        if not inner:
            continue
        if is_equation_ref(inner) or is_subfig_label(inner):
            continue
        if is_table_header and inner.lower() in TABLE_HEADER_UNITS:
            continue
        raw_before = text[:m.start()]
        if raw_before and re.match(r'[A-Za-z0-9_]', raw_before[-1]):
            continue  # Math function call like PL(d0) or f(x)

        before = raw_before.rstrip()
        # Case 1: Full phrase followed by (ACRONYM), e.g., "Internet vạn vật (IoT)"
        if re.fullmatch(r'[A-ZĐ0-9][A-Za-z0-9\-/]{1,14}', inner) and sum(1 for c in inner if c.isupper()) >= 2:
            key = inner.upper()
            if key not in seen_acronyms:
                seen_acronyms.add(key)
                continue
            issues.append(f'({inner}) [lặp lại viết tắt đã giải thích]')
            continue

        # Case 2: ACRONYM followed by (Full expansion), e.g., "IoT (Internet of Things)"
        prev_tok_m = re.search(r'([A-Za-z0-9\-_/]+)$', before)
        if prev_tok_m:
            tok = prev_tok_m.group(1)
            upper_cnt = sum(1 for c in tok if c.isupper())
            if (upper_cnt >= 2 or tok in ('ResNet', 'WiFi')) and len(tok) <= 15:
                key = tok.upper()
                if key not in seen_acronyms:
                    seen_acronyms.add(key)
                    continue
                issues.append(f'({inner}) [giải thích lại viết tắt {tok}]')
                continue

        issues.append(f'({inner})')
    return issues


def parse_citations(text):
    """Extract citation brackets, out-of-order brackets, and individual ref indices."""
    out_of_order = []
    ref_nums = []
    for m in re.finditer(r'\[([\d\s,–\-]+)\]', text):
        raw = m.group(1).strip()
        if not raw or not re.search(r'\d', raw):
            continue
        parts = [p.strip() for p in raw.split(',') if p.strip()]
        seq = []
        ok_order = True
        for part in parts:
            if re.fullmatch(r'\d+', part):
                n = int(part)
                seq.append(n)
                ref_nums.append(n)
            elif re.fullmatch(r'(\d+)\s*[–\-]\s*(\d+)', part):
                a, b = map(int, re.findall(r'\d+', part))
                if a > b:
                    ok_order = False
                else:
                    seq.append(a)
                    ref_nums.extend(range(a, b + 1))
            else:
                ok_order = True
                break
        if len(seq) > 1 and seq != sorted(seq):
            ok_order = False
        if not ok_order:
            out_of_order.append(f'[{raw}]')
    return out_of_order, ref_nums


def audit_docx(path):
    report = {
        'sections': 0,
        'missing_parts': [],
        'normal_style': {},
        'comments_count': 0,
        'em_dashes': [],
        'parentheticals': [],
        'term_warnings': [],
        'do_an_in_chapters': [],
        'chapter_conclusions': [],
        'abbr_warnings': [],
        'table_issues': [],
        'table_style_issues': [],
        'image_issues': [],
        'caption_issues': [],
        'unreferenced_caps': [],
        'dangling_refs': [],
        'equation_issues': [],
        'citation_issues': [],
        'ref_count': 0,
        'number_style': {'dotted': 0, 'undotted': 0, 'sample_dotted': [], 'sample_undotted': []},
        'preface_words': 0,
    }

    with zipfile.ZipFile(path, 'r') as z:
        doc_xml = ET.fromstring(z.read('word/document.xml'))
        styles_xml = ET.fromstring(z.read('word/styles.xml'))
        if 'word/comments.xml' in z.namelist():
            c_xml = ET.fromstring(z.read('word/comments.xml'))
            report['comments_count'] = len(c_xml.findall(f'{{{W_NS}}}comment'))

    # 1. Inspect Normal style
    for st in styles_xml.findall('w:style', NS):
        if st.get(f'{{{W_NS}}}styleId') == 'Normal':
            sz = st.find('w:rPr/w:sz', NS)
            sp = st.find('w:pPr/w:spacing', NS)
            ind = st.find('w:pPr/w:ind', NS)
            jc = st.find('w:pPr/w:jc', NS)
            report['normal_style'] = {
                'sz_half_pt': sz.get(f'{{{W_NS}}}val') if sz is not None else 'docDefault',
                'line': sp.get(f'{{{W_NS}}}line') if sp is not None else None,
                'before': sp.get(f'{{{W_NS}}}before') if sp is not None else None,
                'after': sp.get(f'{{{W_NS}}}after') if sp is not None else None,
                'firstLine': ind.get(f'{{{W_NS}}}firstLine') if ind is not None else None,
                'jc': jc.get(f'{{{W_NS}}}val') if jc is not None else None,
            }
            break

    body = doc_xml.find('w:body', NS)
    children = list(body)
    report['sections'] = len(doc_xml.findall('.//w:sectPr', NS))

    required_parts = {
        'BẢN CAM ĐOAN': False,
        'ĐỀ CƯƠNG': False,
        'LỜI CẢM ƠN': False,
        'MỤC LỤC': False,
        'THUẬT NGỮ VIẾT TẮT': False,
        'LỜI MỞ ĐẦU': False,
        'CHƯƠNG 1': False,
        'KẾT LUẬN': False,
        'TÀI LIỆU THAM KHẢO': False,
    }

    in_main_content = False
    in_chapters = False
    in_preface = False
    in_refs = False
    in_conclusion_ch = None
    conclusion_paras = 0
    seen_acronyms = set()

    defined_caps = {'Hình': set(), 'Bảng': set()}
    referenced_caps = {'Hình': set(), 'Bảng': set()}
    eq_by_ch = {}
    cite_counter = Counter()
    ooo_cites = []
    dotted_samples = []
    undotted_samples = []
    dotted_cnt = 0
    undotted_cnt = 0
    ref_items = 0

    for idx, el in enumerate(children):
        tag = ET.QName(el).localname
        if tag == 'p':
            txt = get_text(el).strip()
            st = get_style(el)
            up = txt.upper()

            for key in list(required_parts):
                if (key in up and idx < 280) or (key in ('CHƯƠNG 1', 'KẾT LUẬN', 'TÀI LIỆU THAM KHẢO') and key in up):
                    required_parts[key] = True

            is_heading = st in ('Heading1', 'Heading2') or el.find('w:pPr/w:sectPr', NS) is not None
            if in_conclusion_ch and is_heading:
                report['chapter_conclusions'].append((in_conclusion_ch, conclusion_paras))
                in_conclusion_ch = None
                conclusion_paras = 0

            if 'LỜI MỞ ĐẦU' in up and (st == 'Heading1' or len(txt) < 30):
                in_main_content = True
                in_chapters = False
                in_preface = True
                in_refs = False
                continue
            if (st == 'Heading1' and 'CHƯƠNG' in up) or re.match(r'^CHƯƠNG\s+\d+\s*:', up):
                in_main_content = True
                in_chapters = True
                in_preface = False
                in_refs = False
                continue
            if up.startswith('KẾT LUẬN') and st == 'Heading1':
                in_main_content = True
                in_chapters = False
                in_preface = False
                in_refs = False
                continue
            if 'TÀI LIỆU THAM KHẢO' in up and (st == 'Heading1' or len(txt) < 30):
                in_main_content = False
                in_chapters = False
                in_preface = False
                in_refs = True
                continue

            if in_refs and txt:
                if re.match(r'^(\[\d+\]|\d+\.)\s+', txt) or el.find('w:pPr/w:numPr', NS) is not None:
                    ref_items += 1
                continue

            if in_preface and txt:
                report['preface_words'] += len(txt.split())
                if el.find('w:pPr/w:sectPr', NS) is not None:
                    in_preface = False

            if re.search(r'(?:^|\d+\.\s*)kết luận chương\s+\d+', txt.lower()) and st in ('Heading2', ''):
                in_conclusion_ch = txt
                conclusion_paras = 0
                continue

            if in_conclusion_ch and txt and not st.startswith('Heading'):
                conclusion_paras += 1

            is_toc = st.startswith('TOC') or (
                el.find('.//w:instrText', NS) is not None
                and 'TOC' in ''.join(i.text or '' for i in el.findall('.//w:instrText', NS))
            )

            # Collect equation numbers from OMML
            if in_main_content and not is_toc:
                mtxt = ''.join(mt.text or '' for mt in el.findall('.//m:t', NS))
                for em in re.finditer(r'#\(?(\d+)\.(\d+)\)?', mtxt):
                    ch_n, eq_n = int(em.group(1)), int(em.group(2))
                    eq_by_ch.setdefault(ch_n, []).append(eq_n)

            if in_main_content and not is_toc and txt:
                prose_txt = get_prose_with_math_ctx(el)
                if '—' in prose_txt or '--' in prose_txt:
                    report['em_dashes'].append((idx, prose_txt[:90]))

                # Check risky/non-standard terminology
                for pat, hint in RISKY_TERMS:
                    if re.search(pat, prose_txt, re.I):
                        report['term_warnings'].append((idx, hint, prose_txt[:80]))

                # Check "đồ án" inside Chapters 1..N
                if in_chapters and re.search(r'\bđồ án\b', prose_txt, re.I):
                    report['do_an_in_chapters'].append((idx, prose_txt[:85]))

                # Check citations
                ooo, rnums = parse_citations(prose_txt)
                if ooo:
                    ooo_cites.append((idx, ', '.join(ooo)))
                cite_counter.update(rnums)

                # Track number formatting consistency (exclude years 1900..2099 and equation/caption tokens)
                if in_chapters:
                    for dm in re.findall(r'\b\d{1,3}\.\d{3}\b', prose_txt):
                        dotted_cnt += 1
                        if len(dotted_samples) < 6 and dm not in dotted_samples:
                            dotted_samples.append(dm)
                    for um in re.findall(r'\b\d{4,6}\b', prose_txt):
                        iv = int(um)
                        if 1900 <= iv <= 2099:
                            continue
                        undotted_cnt += 1
                        if len(undotted_samples) < 6 and um not in undotted_samples:
                            undotted_samples.append(um)

                # Parenthetical rules
                p_issues = analyze_parens(prose_txt, seen_acronyms, is_table_header=False)
                if p_issues:
                    report['parentheticals'].append((idx, ', '.join(p_issues), prose_txt[:90]))

            # Caption placement, style, trailing period, length & cross-ref tracking
            cap_m = re.match(r'^(Hình|Bảng)\s+(\d+\.\d+)\s*([\.:])', txt) if (in_main_content and not is_toc) else None
            if cap_m and (st in ('Hnh', 'Hình', 'Bng', 'Bảng', 'Caption') or cap_m.group(3) == '.'):
                kind_lbl, num_lbl = cap_m.group(1), cap_m.group(2)
                is_tbl_cap = (kind_lbl == 'Bảng')
                is_real_caption = st in ('Hnh', 'Hình', 'Bng', 'Bảng', 'Caption') or (
                    len(txt) < 150 and (is_tbl_cap and idx + 1 < len(children) and ET.QName(children[idx + 1]).localname == 'tbl')
                )
                if is_real_caption:
                    defined_caps[kind_lbl].add(num_lbl)
                    if is_tbl_cap:
                        if st not in ('Bng', 'Bảng', 'Caption'):
                            report['caption_issues'].append(f'Block {idx}: "{txt[:45]}" chưa dùng style Bảng')
                        if idx + 1 >= len(children) or ET.QName(children[idx + 1]).localname != 'tbl':
                            report['caption_issues'].append(f'Block {idx}: "{txt[:45]}" không đứng ngay trên bảng')
                    else:
                        if st not in ('Hnh', 'Hình', 'Caption'):
                            report['caption_issues'].append(f'Block {idx}: "{txt[:45]}" chưa dùng style Hình')
                    if not txt.endswith('.'):
                        report['caption_issues'].append(f'Block {idx}: Caption thiếu dấu chấm cuối -> "{txt[:55]}"')
                    if len(txt) > 130:
                        report['caption_issues'].append(f'Block {idx}: Caption hơi dài ({len(txt)} ký tự) -> "{txt[:55]}..."')
                else:
                    referenced_caps[kind_lbl].add(num_lbl)
            elif in_main_content and not is_toc and txt:
                for rm in re.finditer(r'\b(Hình|Bảng)\s+(\d+\.\d+)', txt):
                    referenced_caps[rm.group(1)].add(rm.group(2))

            # Image dimensions check
            if in_main_content:
                for ext in el.findall('.//wp:extent', NS):
                    cx = int(ext.get('cx', 0)) / EMU_PER_CM
                    cy = int(ext.get('cy', 0)) / EMU_PER_CM
                    if cy > 13.8:
                        report['image_issues'].append(f'Block {idx}: Ảnh cao {cy:.1f} cm (>13.8 cm, dễ đẩy sang trang sau gây trống trang)')
                    elif 0 < cx < 7.5:
                        report['image_issues'].append(f'Block {idx}: Ảnh hẹp {cx:.1f} cm (<7.5 cm, kiểm tra độ rõ chữ)')

        elif tag == 'tbl':
            trs = el.findall('w:tr', NS)
            if not trs:
                continue
            hdr_text = ' | '.join(get_text(tc).strip() for tc in trs[0].findall('w:tc', NS))

            # Check THUAT NGU VIET TAT table
            if 'Từ viết tắt' in hdr_text and 'Tiếng Anh' in hdr_text:
                for r_i, tr in enumerate(trs[1:], start=1):
                    tcs = tr.findall('w:tc', NS)
                    if tcs:
                        acr = get_text(tcs[0]).strip()
                        if acr and (acr.lower() in NON_ACRONYM_ENTRIES or (len(acr) > 5 and acr.islower())):
                            report['abbr_warnings'].append(f'Hàng {r_i}: "{acr}" có thể không phải từ viết tắt thực sự')
                continue

            if not in_main_content:
                continue

            # Pagination hardening checks
            missing_cantsplit = sum(1 for tr in trs if tr.find('w:trPr/w:cantSplit', NS) is None)
            has_tblhdr = trs[0].find('w:trPr/w:tblHeader', NS) is not None
            if missing_cantsplit or not has_tblhdr:
                report['table_issues'].append(
                    f'Bảng block {idx} ({len(trs)} hàng): thiếu tblHeader={not has_tblhdr}, thiếu cantSplit={missing_cantsplit} hàng'
                )
            elif len(trs) <= 18:
                no_kn = sum(
                    1 for tr in trs[:-1]
                    if all(p.find('w:pPr/w:keepNext', NS) is None for p in tr.findall('w:tc/w:p', NS))
                )
                if no_kn > 0:
                    report['table_issues'].append(
                        f'Bảng block {idx} ({len(trs)} hàng): {no_kn} hàng đầu thiếu keepNext (có thể bị tách đôi giữa 2 trang)'
                    )

            # Styling checks (no background fill, black borders, preserve 13 pt)
            non_white_fills = sorted(set(
                sh.get(f'{{{W_NS}}}fill')
                for sh in el.findall('.//w:shd', NS)
                if (sh.get(f'{{{W_NS}}}fill') or '').upper() not in ('', 'AUTO', 'FFFFFF')
            ))
            non_black_borders = sorted(set(
                bd.get(f'{{{W_NS}}}color')
                for bd in el.findall('.//w:tblBorders/*', NS)
                if (bd.get(f'{{{W_NS}}}color') or '').upper() not in ('', 'AUTO', '000000')
            ))
            small_szs = sorted(set(
                int(sz.get(f'{{{W_NS}}}val')) / 2
                for sz in el.findall('.//w:sz', NS)
                if sz.get(f'{{{W_NS}}}val') and int(sz.get(f'{{{W_NS}}}val')) < 26
            ))
            style_msgs = []
            if non_white_fills:
                style_msgs.append(f'có tô màu nền {non_white_fills[:3]}')
            if non_black_borders:
                style_msgs.append(f'viền khác đen {non_black_borders[:3]}')
            if small_szs:
                style_msgs.append(f'cỡ chữ < 13 pt ({small_szs})')
            if style_msgs:
                report['table_style_issues'].append(f'Bảng block {idx}: ' + ', '.join(style_msgs))

            # Table cell prose checks
            for r_i, tr in enumerate(trs):
                for tc in tr.findall('w:tc', NS):
                    ctext = get_text(tc).strip()
                    if not ctext:
                        continue
                    if '—' in ctext:
                        report['em_dashes'].append((f'tbl@{idx}:r{r_i}', ctext[:70]))
                    pi = analyze_parens(ctext, seen_acronyms, is_table_header=(r_i == 0))
                    if pi:
                        report['parentheticals'].append((f'tbl@{idx}:r{r_i}', ', '.join(pi), ctext[:70]))

    if in_conclusion_ch:
        report['chapter_conclusions'].append((in_conclusion_ch, conclusion_paras))

    # Finalize equation continuity
    for ch_n, nums in sorted(eq_by_ch.items()):
        c = Counter(nums)
        dups = sorted(n for n, cnt in c.items() if cnt > 1)
        expected = list(range(1, max(nums) + 1))
        missing = sorted(set(expected) - set(nums))
        if missing:
            report['equation_issues'].append(f'Chương {ch_n}: khuyết số công thức {[f"({ch_n}.{m})" for m in missing]}')
        if dups:
            report['equation_issues'].append(f'Chương {ch_n}: trùng số công thức {[f"({ch_n}.{d})" for d in dups]}')

    # Finalize citation checks
    report['ref_count'] = ref_items
    for loc, br in ooo_cites:
        report['citation_issues'].append(f'Block {loc}: trích dẫn không tăng dần {br}')
    over_cited = [(r, cnt) for r, cnt in cite_counter.most_common() if cnt > 2]
    if over_cited:
        top_str = ', '.join(f'[{r}]×{cnt}' for r, cnt in over_cited[:8])
        report['citation_issues'].append(f'Nguồn trích dẫn > 2 lần (nên cân nhắc bổ sung nguồn thay thế): {top_str}')
    if ref_items > 0:
        out_of_range = sorted(r for r in cite_counter if r < 1 or r > ref_items)
        if out_of_range:
            report['citation_issues'].append(f'Trích dẫn vượt ngoài danh mục TLTK (1..{ref_items}): {out_of_range}')

    # Finalize caption cross-ref checks
    for kind_lbl in ('Hình', 'Bảng'):
        for num_lbl in sorted(defined_caps[kind_lbl] - referenced_caps[kind_lbl]):
            report['unreferenced_caps'].append(f'{kind_lbl} {num_lbl}')
        for num_lbl in sorted(referenced_caps[kind_lbl] - defined_caps[kind_lbl]):
            report['dangling_refs'].append(f'{kind_lbl} {num_lbl}')

    report['number_style'] = {
        'dotted': dotted_cnt,
        'undotted': undotted_cnt,
        'sample_dotted': dotted_samples,
        'sample_undotted': undotted_samples,
    }
    report['missing_parts'] = [k for k, v in required_parts.items() if not v]
    return report


def apply_layout_fixes(src_path, dst_path):
    """Apply safe XML pagination hardening (cantSplit, tblHeader, keepNext) without altering font sizes."""
    with zipfile.ZipFile(src_path, 'r') as zin:
        doc_xml = ET.fromstring(zin.read('word/document.xml'))
        body = doc_xml.find('w:body', NS)
        children = list(body)
        in_main = False
        fixed_tables = 0
        fixed_caps = 0

        for idx, el in enumerate(children):
            tag = ET.QName(el).localname
            if tag == 'p':
                txt = get_text(el).strip()
                st = get_style(el)
                up = txt.upper()
                if 'LỜI MỞ ĐẦU' in up or up.startswith('CHƯƠNG '):
                    in_main = True
                if st in ('Bng', 'Bảng') or (in_main and re.match(r'^Bảng\s+\d+\.\d+', txt)):
                    pPr = el.find('w:pPr', NS)
                    if pPr is None:
                        pPr = ET.Element(f'{{{W_NS}}}pPr')
                        el.insert(0, pPr)
                    if pPr.find('w:keepNext', NS) is None:
                        ET.SubElement(pPr, f'{{{W_NS}}}keepNext')
                        fixed_caps += 1
                if in_main and el.findall('.//w:drawing', NS) and idx + 1 < len(children):
                    nxt = children[idx + 1]
                    if ET.QName(nxt).localname == 'p' and get_text(nxt).strip().startswith('Hình'):
                        pPr = el.find('w:pPr', NS)
                        if pPr is None:
                            pPr = ET.Element(f'{{{W_NS}}}pPr')
                            el.insert(0, pPr)
                        if pPr.find('w:keepNext', NS) is None:
                            ET.SubElement(pPr, f'{{{W_NS}}}keepNext')
                            fixed_caps += 1

            elif tag == 'tbl':
                trs = el.findall('w:tr', NS)
                if not trs:
                    continue
                hdr_txt = get_text(trs[0]).strip()
                is_abbr = ('Từ viết tắt' in hdr_txt and 'Tiếng Anh' in hdr_txt)
                if not in_main and not is_abbr:
                    continue
                for r_i, tr in enumerate(trs):
                    trPr = tr.find('w:trPr', NS)
                    if trPr is None:
                        trPr = ET.Element(f'{{{W_NS}}}trPr')
                        tr.insert(0, trPr)
                    if trPr.find('w:cantSplit', NS) is None:
                        ET.SubElement(trPr, f'{{{W_NS}}}cantSplit')
                    if r_i == 0 and trPr.find('w:tblHeader', NS) is None:
                        ET.SubElement(trPr, f'{{{W_NS}}}tblHeader')
                    if in_main and len(trs) <= 18 and r_i < len(trs) - 1:
                        for p in tr.findall('w:tc/w:p', NS):
                            pPr = p.find('w:pPr', NS)
                            if pPr is None:
                                pPr = ET.Element(f'{{{W_NS}}}pPr')
                                p.insert(0, pPr)
                            if pPr.find('w:keepNext', NS) is None:
                                ET.SubElement(pPr, f'{{{W_NS}}}keepNext')
                fixed_tables += 1

        new_doc_bytes = ET.tostring(doc_xml, xml_declaration=True, encoding='UTF-8', standalone=True)
        with zipfile.ZipFile(dst_path, 'w', zipfile.ZIP_DEFLATED) as zout:
            for item in zin.infolist():
                if item.filename == 'word/document.xml':
                    zout.writestr(item.filename, new_doc_bytes)
                else:
                    zout.writestr(item.filename, zin.read(item.filename))
    return fixed_tables, fixed_caps


def export_pdf(docx_path, pdf_path):
    """Export DOCX to PDF using Word COM on Windows or LibreOffice."""
    abs_doc = os.path.abspath(docx_path)
    abs_pdf = os.path.abspath(pdf_path)
    if sys.platform == 'win32':
        try:
            import win32com.client
            word = win32com.client.DispatchEx('Word.Application')
            word.Visible = False
            word.DisplayAlerts = 0
            doc = word.Documents.Open(abs_doc, ReadOnly=True)
            doc.ExportAsFixedFormat(abs_pdf, 17)
            doc.Close(False)
            word.Quit()
            return True
        except Exception:
            pass
    soffice = shutil.which('soffice') or shutil.which('libreoffice')
    if soffice:
        out_dir = os.path.dirname(abs_pdf)
        subprocess.run([soffice, '--headless', '--convert-to', 'pdf', '--outdir', out_dir, abs_doc], check=True)
        gen = os.path.join(out_dir, os.path.splitext(os.path.basename(abs_doc))[0] + '.pdf')
        if gen != abs_pdf and os.path.exists(gen):
            shutil.move(gen, abs_pdf)
        return os.path.exists(abs_pdf)
    return False


def audit_pdf(pdf_path):
    """Check preface page count (must be 1) and large bottom trailing whitespace."""
    try:
        import pymupdf as fitz
    except ImportError:
        import fitz
    doc = fitz.open(pdf_path)
    info = {'total_pages': len(doc), 'preface_pages': [], 'chapter_starts': [], 'sparse_pages': []}
    for i, page in enumerate(doc):
        blocks = page.get_text('blocks')
        body_lines = []
        for b in blocks:
            if b[1] > page.rect.height * 0.08 and b[3] < page.rect.height * 0.90 and b[4].strip():
                body_lines.extend(b[4].splitlines())
        body_txt = '\n'.join(body_lines)
        up = body_txt.upper()
        is_toc_page = any(re.search(r'\.{3,}\s*\d+\s*$', ln) for ln in body_lines) or 'MỤC LỤC' in up
        if not is_toc_page and any(re.fullmatch(r'LỜI MỞ ĐẦU', ln.strip().upper()) for ln in body_lines):
            info['preface_pages'].append(i + 1)
        if not is_toc_page and any(re.match(r'^CHƯƠNG\s+\d+\s*:', ln.strip().upper()) for ln in body_lines):
            info['chapter_starts'].append(i + 1)
        max_y = 0.0
        for b in blocks:
            _, y0, _, y1, btxt = b[:5]
            if y0 > page.rect.height * 0.09 and y1 < page.rect.height * 0.90 and btxt.strip():
                max_y = max(max_y, y1)
        for img in page.get_image_info():
            bbox = img.get('bbox')
            if bbox and bbox[3] < page.rect.height * 0.90:
                max_y = max(max_y, bbox[3])
        ratio = max_y / page.rect.height if page.rect.height else 0
        if info['chapter_starts'] and i + 1 > info['chapter_starts'][0] and 0.15 < ratio < 0.52:
            info['sparse_pages'].append((i + 1, round(ratio * 100, 1)))
    return info


def main():
    parser = argparse.ArgumentParser(description='Kiểm định đồ án tốt nghiệp PTIT (.docx / PDF)')
    parser.add_argument('docx', help='Đường dẫn tệp .docx cần kiểm tra')
    parser.add_argument('--fix-layout', action='store_true', help='Xuất bản sao *_fixed.docx đã bật cantSplit/tblHeader/keepNext (giữ nguyên cỡ chữ bảng)')
    parser.add_argument('--pdf', help='Đường dẫn file PDF có sẵn để kiểm định dàn trang')
    parser.add_argument('--export-pdf', action='store_true', help='Tự xuất PDF qua Word/LibreOffice để kiểm định dàn trang')
    args = parser.parse_args()

    res = audit_docx(args.docx)
    print(f'=== KIỂM ĐỊNH ĐỒ ÁN PTIT: {args.docx} ===')
    print(f'- Sections: {res["sections"]} | Normal style: {res["normal_style"]}')
    print(f'- Nhận xét nhúng (word/comments.xml): {res["comments_count"]}')
    print(f'- Thiếu thành phần bắt buộc: {res["missing_parts"] or "Không"}')
    print(f'- Lời mở đầu: ~{res["preface_words"]} từ')
    for title, cnt in res['chapter_conclusions']:
        mark = 'OK (1 đoạn)' if cnt == 1 else f'CẦN SỬA ({cnt} đoạn)'
        print(f'  * {title}: {mark}')
    print(f'- Dấu gạch ngang dài (— / --): {len(res["em_dashes"])}')
    for loc, s in res['em_dashes'][:10]:
        print(f'    [{loc}] {s}')
    print(f'- Chú thích ngoặc đơn ngoài quy chuẩn: {len(res["parentheticals"])}')
    for loc, p_txt, ctx in res['parentheticals'][:15]:
        print(f'    [{loc}] {p_txt}  <-- "{ctx}"')
    print(f'- Cảnh báo thuật ngữ / câu tuyệt đối: {len(res["term_warnings"])}')
    for loc, hint, ctx in res['term_warnings'][:12]:
        print(f'    [blk {loc}] {hint}  <-- "{ctx}"')
    print(f'- Từ "đồ án" trong Chương 1..N: {len(res["do_an_in_chapters"])}')
    for loc, ctx in res['do_an_in_chapters'][:8]:
        print(f'    [blk {loc}] {ctx}')
    print(f'- Cảnh báo bảng Thuật ngữ viết tắt: {len(res["abbr_warnings"])}')
    for w in res['abbr_warnings']:
        print(f'    {w}')
    print(f'- Liên tục số thứ tự công thức: {len(res["equation_issues"])}')
    for eq in res['equation_issues']:
        print(f'    {eq}')
    print(f'- Trích dẫn & TLTK ({res["ref_count"]} tài liệu): {len(res["citation_issues"])}')
    for ci in res['citation_issues'][:10]:
        print(f'    {ci}')
    print(f'- Vấn đề caption Hình/Bảng: {len(res["caption_issues"])}')
    for c in res['caption_issues'][:10]:
        print(f'    {c}')
    print(f'- Caption chưa được dẫn chiếu trong bài: {res["unreferenced_caps"][:10] or "Không"}')
    print(f'- Dẫn chiếu Hình/Bảng không tồn tại: {res["dangling_refs"][:10] or "Không"}')
    ns_info = res['number_style']
    if ns_info['dotted'] and ns_info['undotted']:
        print(f'- Nhất quán hàng nghìn: TRỘN LẪN (có chấm: {ns_info["dotted"]} {ns_info["sample_dotted"]} | không chấm: {ns_info["undotted"]} {ns_info["sample_undotted"]})')
    else:
        print(f'- Nhất quán hàng nghìn: OK (có chấm={ns_info["dotted"]}, không chấm={ns_info["undotted"]})')
    print(f'- Vấn đề ngắt/giữ bảng 1 trang: {len(res["table_issues"])}')
    for t in res['table_issues'][:10]:
        print(f'    {t}')
    print(f'- Vấn đề định dạng bảng (màu/viền/<13pt): {len(res["table_style_issues"])}')
    for ts in res['table_style_issues'][:10]:
        print(f'    {ts}')
    print(f'- Vấn đề kích thước ảnh: {len(res["image_issues"])}')
    for im in res['image_issues'][:10]:
        print(f'    {im}')

    if args.fix_layout:
        base, ext = os.path.splitext(args.docx)
        fixed_path = f'{base}_fixed{ext}'
        ft, fc = apply_layout_fixes(args.docx, fixed_path)
        print(f'\n[FIX LAYOUT] Đã lưu {fixed_path} (chuẩn hóa {ft} bảng, {fc} caption/hình keepNext; giữ nguyên cỡ chữ)')

    pdf_path = args.pdf
    if args.export_pdf and not pdf_path:
        pdf_path = os.path.splitext(args.docx)[0] + '_audit.pdf'
        if export_pdf(args.docx, pdf_path):
            print(f'\n[PDF EXPORT] Đã xuất {pdf_path}')
        else:
            print('\n[PDF EXPORT] Không tìm thấy Word COM / LibreOffice để xuất PDF.')
            pdf_path = None

    if pdf_path and os.path.exists(pdf_path):
        pinfo = audit_pdf(pdf_path)
        print(f'\n=== KIỂM ĐỊNH DÀN TRANG PDF ({pinfo["total_pages"]} trang) ===')
        print(f'- Trang có LỜI MỞ ĐẦU: {pinfo["preface_pages"]} | Chương bắt đầu tại trang: {pinfo["chapter_starts"]}')
        if pinfo['preface_pages'] and pinfo['chapter_starts']:
            span = pinfo['chapter_starts'][0] - pinfo['preface_pages'][0]
            print(f'- Độ dài thực tế LỜI MỞ ĐẦU: {span} trang ({"ĐẠT" if span == 1 else "CẦN RÚT/CHỈNH ĐỂ ĐÚNG 1 TRANG"})')
        print(f'- Trang có thể bị trống nhiều ở cuối (<52% chiều cao nội dung): {pinfo["sparse_pages"] or "Không"}')


if __name__ == '__main__':
    main()
