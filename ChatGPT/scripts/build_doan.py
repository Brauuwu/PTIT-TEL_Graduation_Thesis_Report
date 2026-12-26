#!/usr/bin/env python3
"""
build_doan.py — Chuyển Markdown (kèm YAML front matter) thành Đồ án tốt nghiệp PTIT (.docx)
dựa trên template ptit-doan-template.docx (chuẩn V23).
"""

import copy
import io
import os
import re
import zipfile
import lxml.etree as ET
from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt

W_NS = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
XML_NS = "http://www.w3.org/XML/1998/namespace"
R_NS = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
NS = {"w": W_NS, "r": R_NS}

MAX_IMG_W_CM = 14.2
MAX_IMG_H_CM = 12.2
EMU_PER_CM = 360000.0

INLINE_RE = re.compile(r"(\*\*\*.*?\*\*\*|\*\*.*?\*\*|\*[^*\s][^*]*?\*|\*[^*\s]\*|`[^`]+`)")


def find_template(explicit=None):
    if explicit and os.path.exists(explicit):
        return explicit
    here = os.path.dirname(os.path.abspath(__file__))
    candidates = [
        os.path.join(here, "..", "assets", "ptit-doan-template.docx"),
        os.path.join(here, "assets", "ptit-doan-template.docx"),
        os.path.join(here, "ptit-doan-template.docx"),
    ]
    for c in candidates:
        if os.path.exists(c):
            return os.path.abspath(c)
    raise FileNotFoundError("Không tìm thấy template ptit-doan-template.docx")


def set_para_text_keep_style(p_el, text):
    runs = p_el.findall(qn("w:r"))
    if not runs:
        r = OxmlElement("w:r")
        t = OxmlElement("w:t")
        t.set(qn("xml:space"), "preserve")
        t.text = text
        r.append(t)
        p_el.append(r)
        return
    r0 = runs[0]
    for r in runs[1:]:
        p_el.remove(r)
    for ch in list(r0):
        if ch.tag != qn("w:rPr"):
            r0.remove(ch)
    t = OxmlElement("w:t")
    t.set(qn("xml:space"), "preserve")
    t.text = text
    r0.append(t)


def replace_tokens_in_tree(root, mapping):
    for t in root.iter(qn("w:t")):
        if not t.text:
            continue
        val = t.text
        changed = False
        for k, v in mapping.items():
            if k in val:
                val = val.replace(k, str(v))
                changed = True
        if changed:
            t.text = val


def add_inline_runs(p, text, base_size_pt=13):
    pos = 0
    for m in INLINE_RE.finditer(text):
        if m.start() > pos:
            r = p.add_run(text[pos:m.start()])
            r.font.name = "Times New Roman"
            r.font.size = Pt(base_size_pt)
        tok = m.group(0)
        b = tok.startswith("**")
        it = (tok.startswith("*") and not tok.startswith("**")) or tok.startswith("***")
        code = tok.startswith("`")
        inner = tok.strip("*`")
        r = p.add_run(inner)
        r.font.name = "Consolas" if code else "Times New Roman"
        r.font.size = Pt(base_size_pt - 1 if code else base_size_pt)
        r.bold = b
        r.italic = it
        pos = m.end()
    if pos < len(text):
        r = p.add_run(text[pos:])
        r.font.name = "Times New Roman"
        r.font.size = Pt(base_size_pt)


def _normalize_students(meta):
    raw = meta.get("students") or meta.get("sinh_vien") or []
    out = []
    if isinstance(raw, dict):
        raw = [raw]
    for item in raw:
        if isinstance(item, dict):
            out.append({
                "name": str(item.get("name") or item.get("ho_ten") or "Nguyễn Văn A"),
                "msv": str(item.get("msv") or item.get("ma_sv") or "B22DCVT000"),
                "class": str(item.get("class") or item.get("lop") or meta.get("lop", "D22VT")),
            })
        else:
            s = str(item)
            out.append({"name": s, "msv": str(meta.get("msv", "B22DCVT000")), "class": str(meta.get("lop", "D22VT"))})
    if not out:
        out.append({"name": "Nguyễn Văn A", "msv": "B22DCVT000", "class": "D22VT"})
    return out


def _split_chapters(blocks):
    """Tách danh sách block từ parse_markdown thành preface, chapters, conclusion, refs."""
    preface = []
    chapters = []
    conclusion = []
    refs = []
    cur_section = None
    cur_ch = None

    for b in blocks:
        kind = b[0]
        if kind == "h" and b[1] == 1:
            title = b[2].strip()
            up = title.upper()
            if "LỜI MỞ ĐẦU" in up:
                cur_section = "preface"
                cur_ch = None
                continue
            if up.startswith("KẾT LUẬN"):
                cur_section = "conclusion"
                cur_ch = None
                continue
            if "TÀI LIỆU THAM KHẢO" in up:
                cur_section = "refs"
                cur_ch = None
                continue
            # Chapter
            cur_section = "chapter"
            m = re.match(r"^(?:CHƯƠNG\s+)?(\d+)\s*[:\.\-]\s*(.+)$", title, re.I)
            if m:
                ch_num = int(m.group(1))
                ch_title = m.group(2).strip()
            else:
                ch_num = len(chapters) + 1
                ch_title = re.sub(r"^CHƯƠNG\s*\d*\s*[:\.\-]?\s*", "", title, flags=re.I).strip()
            cur_ch = {"num": ch_num, "title": ch_title, "blocks": []}
            chapters.append(cur_ch)
            continue

        if cur_section == "preface":
            preface.append(b)
        elif cur_section == "chapter" and cur_ch is not None:
            cur_ch["blocks"].append(b)
        elif cur_section == "conclusion":
            conclusion.append(b)
        elif cur_section == "refs":
            refs.append(b)
        else:
            # Mặc định trước Chương 1 mà chưa đặt heading Lời mở đầu
            preface.append(b)

    return preface, chapters, conclusion, refs


def _build_header_xml(template_hdr_bytes, right_title):
    hdr = ET.fromstring(template_hdr_bytes)
    for p in hdr.findall(".//w:p", NS):
        txt = "".join(t.text or "" for t in p.findall(".//w:t", NS)).strip()
        if txt.startswith("Chương ") or "{{CHUONG_" in txt:
            set_para_text_keep_style(p, right_title)
    return ET.tostring(hdr, xml_declaration=True, encoding="UTF-8", standalone=True)


def _prepare_template_stream(tpl_path, meta, chapters):
    """Cập nhật header/footer/settings trong template trước khi mở bằng python-docx."""
    students = _normalize_students(meta)
    default_ftr = ", ".join(s["name"] for s in students) + (f", {students[0]['class']}" if students[0]["class"] else "")
    footer_author = str(meta.get("footer_author") or meta.get("tac_gia_footer") or default_ftr)

    buf = io.BytesIO()
    with zipfile.ZipFile(tpl_path, "r") as zin:
        sample_ch_hdr = zin.read("word/header9.xml")
        rels_root = ET.fromstring(zin.read("word/_rels/document.xml.rels"))
        ct_root = ET.fromstring(zin.read("[Content_Types].xml"))
        settings_root = ET.fromstring(zin.read("word/settings.xml"))

        # Bật updateFields để Word cập nhật Mục lục/Hình/Bảng khi mở
        if settings_root.find(qn("w:updateFields")) is None:
            uf = ET.Element(qn("w:updateFields"))
            uf.set(qn("w:val"), "true")
            settings_root.insert(0, uf)

        extra_headers = {}
        # Map chapter 1..3 -> header9..11, chapter >=4 -> header14+
        ch_rids = {}
        existing_rids = {r.get("Id") for r in rels_root}
        target_to_rid = {r.get("Target"): r.get("Id") for r in rels_root}

        for i, ch in enumerate(chapters):
            hdr_title = f"Chương {ch['num']}: {ch['title']}"
            if i < 3:
                target = f"header{9 + i}.xml"
                extra_headers[f"word/{target}"] = _build_header_xml(sample_ch_hdr, hdr_title)
                ch_rids[i] = target_to_rid[target]
            else:
                hnum = 14 + (i - 3)
                target = f"header{hnum}.xml"
                extra_headers[f"word/{target}"] = _build_header_xml(sample_ch_hdr, hdr_title)
                # Register rel + content type
                rid = f"rIdHdr{hnum}"
                while rid in existing_rids:
                    rid += "x"
                existing_rids.add(rid)
                rel_el = ET.SubElement(rels_root, "{http://schemas.openxmlformats.org/package/2006/relationships}Relationship")
                rel_el.set("Id", rid)
                rel_el.set("Type", "http://schemas.openxmlformats.org/officeDocument/2006/relationships/header")
                rel_el.set("Target", target)
                ov = ET.SubElement(ct_root, "{http://schemas.openxmlformats.org/package/2006/content-types}Override")
                ov.set("PartName", f"/word/{target}")
                ov.set("ContentType", "application/vnd.openxmlformats-officedocument.wordprocessingml.header+xml")
                ch_rids[i] = rid

        with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as zout:
            for item in zin.infolist():
                fn = item.filename
                if fn == "word/footer2.xml":
                    ftr = ET.fromstring(zin.read(fn))
                    replace_tokens_in_tree(ftr, {"{{TAC_GIA_FOOTER}}": footer_author})
                    zout.writestr(fn, ET.tostring(ftr, xml_declaration=True, encoding="UTF-8", standalone=True))
                elif fn in extra_headers:
                    zout.writestr(fn, extra_headers[fn])
                elif fn == "word/_rels/document.xml.rels":
                    zout.writestr(fn, ET.tostring(rels_root, xml_declaration=True, encoding="UTF-8", standalone=True))
                elif fn == "[Content_Types].xml":
                    zout.writestr(fn, ET.tostring(ct_root, xml_declaration=True, encoding="UTF-8", standalone=True))
                elif fn == "word/settings.xml":
                    zout.writestr(fn, ET.tostring(settings_root, xml_declaration=True, encoding="UTF-8", standalone=True))
                else:
                    zout.writestr(fn, zin.read(fn))
            for fn, data in extra_headers.items():
                if fn not in {it.filename for it in zin.infolist()}:
                    zout.writestr(fn, data)

    buf.seek(0)
    return buf, target_to_rid, ch_rids


def _fill_front_matter(doc, meta, chapters):
    students = _normalize_students(meta)
    sv1 = students[0]
    sv2 = students[1] if len(students) > 1 else None
    title = str(meta.get("title") or meta.get("de_tai") or "TÊN ĐỀ TÀI ĐỒ ÁN TỐT NGHIỆP")
    faculty = str(meta.get("faculty") or meta.get("khoa") or "Khoa Viễn thông I")
    dept = str(meta.get("department") or meta.get("bo_mon") or "Bộ môn Tín hiệu Hệ thống")
    nhom = str(meta.get("nhom") or "Nhóm ...")
    nhom_num = re.sub(r"^\D*", "", nhom).strip() or "..."
    sv_names_upper = ", ".join(s["name"].upper() for s in students)

    mapping = {
        "{{NHOM_HOA}}": nhom.upper(),
        "{{NHOM}}": nhom_num,
        "{{DANH_SACH_SV_HOA}}": sv_names_upper,
        "{{TEN_DE_TAI_HOA}}": title.upper(),
        "{{TEN_DE_TAI}}": title,
        "{{KHOA_HOA}}": faculty.upper(),
        "{{KHOA}}": faculty,
        "{{BO_MON_HOA}}": dept.upper(),
        "{{SV1_HOTEN}}": sv1["name"],
        "{{SV1_MSV}}": sv1["msv"],
        "{{SV1_LOP}}": sv1["class"],
        "{{SV2_HOTEN}}": sv2["name"] if sv2 else "",
        "{{SV2_MSV}}": sv2["msv"] if sv2 else "",
        "{{SV2_LOP}}": sv2["class"] if sv2 else "",
        "{{GVHD}}": str(meta.get("supervisor") or meta.get("gvhd") or "TS. ..."),
        "{{TRUONG_BO_MON}}": str(meta.get("chair") or meta.get("truong_bo_mon") or "PGS.TS. ..."),
        "{{THANG_NAM}}": str(meta.get("month_year") or meta.get("thang_nam") or "12/2026"),
        "{{NAM}}": str(meta.get("year") or meta.get("nam") or "2026"),
        "{{KHOA_HOC}}": str(meta.get("cohort") or meta.get("khoa_hoc") or "2022 – 2026"),
        "{{NGANH}}": str(meta.get("major") or meta.get("nganh") or "Kỹ thuật Điện tử Viễn thông"),
        "{{HE_DAO_TAO}}": str(meta.get("system") or meta.get("he_dao_tao") or "Chính quy"),
        "{{NGAY_GIAO}}": str(meta.get("assign_date") or meta.get("ngay_giao") or ".../.../2026"),
        "{{NGAY_NOP}}": str(meta.get("submit_date") or meta.get("ngay_nop") or ".../.../2026"),
        "{{DON_VI_THUC_TAP}}": str(meta.get("internship") or meta.get("don_vi_thuc_tap") or "đơn vị thực tập"),
    }
    for i in range(1, 4):
        ch_t = chapters[i - 1]["title"] if i - 1 < len(chapters) else f"Nội dung chương {i}"
        mapping[f"{{{{CHUONG_{i}}}}}"] = ch_t
        mapping[f"{{{{CHUONG_{i}_HOA}}}}"] = ch_t.upper()

    body = doc._body._body
    replace_tokens_in_tree(body, mapping)

    # Cập nhật text và cỡ chữ gáy sách cho vừa 1 dòng đứng nếu tên đề tài dài
    spine_tbl = body[0]
    if spine_tbl.tag == qn("w:tbl"):
        spine_ps = spine_tbl.findall(".//w:p", NS)
        if spine_ps:
            sp_txt = "".join(t.text or "" for t in spine_ps[0].findall(".//w:t", NS))
            sp_txt = re.sub(r"\s{4,}", "    ", sp_txt)
            set_para_text_keep_style(spine_ps[0], sp_txt)
            if len(sp_txt) > 70:
                target_sz = "14" if len(sp_txt) > 110 else ("16" if len(sp_txt) > 85 else "18")
                for sz in spine_ps[0].findall(".//w:sz", NS) + spine_ps[0].findall(".//w:szCs", NS):
                    sz.set(qn("w:val"), target_sz)

    # Nếu tên đề tài dài (>50 ký tự) thì bớt các dòng trống trước "Hà Nội, Tháng..." để bìa không tràn trang
    if len(title) > 50:
        drop_max = 5 if len(title) > 65 else 2
        anchor_idxs = []
        for idx_b, el_b in enumerate(list(body)[:42]):
            if el_b.tag == qn("w:p"):
                t_b = "".join(x.text or "" for x in el_b.findall(".//w:t", NS)).strip()
                if t_b.startswith("Hà Nội, Tháng"):
                    anchor_idxs.append(idx_b)
        to_remove = []
        for a_idx in anchor_idxs:
            dropped = 0
            for j in range(a_idx - 1, max(-1, a_idx - 9), -1):
                if dropped >= drop_max:
                    break
                cand = body[j]
                if cand.tag == qn("w:p") and not "".join(x.text or "" for x in cand.findall(".//w:t", NS)).strip():
                    if cand.find(".//w:drawing", NS) is None and cand.find("w:pPr/w:sectPr", NS) is None and cand.find(".//w:br", NS) is None:
                        to_remove.append(cand)
                        dropped += 1
        for el_rm in to_remove:
            body.remove(el_rm)

    # Nếu chỉ có 1 SV: xóa các dòng SV2 trống trên bìa/đề cương/cam đoan
    if sv2 is None:
        for p in list(body.findall(".//w:p", NS)):
            txt = "".join(t.text or "" for t in p.findall(".//w:t", NS)).strip()
            if txt in ("- Mã SV:", "2) ;", "2) ;Lớp:", "Sinh viên", "") and len(p.findall(".//w:t", NS)) > 0:
                if "2)" in txt or txt == "- Mã SV:":
                    parent = p.getparent()
                    if parent is not None:
                        parent.remove(p)

    # Cập nhật Lý do chọn đề tài & Tài liệu đề cương nếu user cung cấp
    reasons = meta.get("research_reason") or []
    outline_refs = meta.get("outline_refs") or []
    ack_paras = meta.get("acknowledgement") or []
    ethics_paras = meta.get("ethics")

    for p in list(body.findall("w:p", NS)):
        txt = "".join(t.text or "" for t in p.findall(".//w:t", NS)).strip()
        if txt.startswith("{{LY_DO_CHON_DE_TAI_DOAN_1}}") and len(reasons) >= 1:
            set_para_text_keep_style(p, str(reasons[0]))
        elif txt.startswith("{{LY_DO_CHON_DE_TAI_DOAN_2}}"):
            if len(reasons) >= 2:
                set_para_text_keep_style(p, str(reasons[1]))
            elif reasons:
                body.remove(p)
        elif txt.startswith("[1] {{TAILIEU_DECUONG_1}}") and len(outline_refs) >= 1:
            set_para_text_keep_style(p, str(outline_refs[0]))
        elif txt.startswith("[2] {{TAILIEU_DECUONG_2}}") and len(outline_refs) >= 2:
            set_para_text_keep_style(p, str(outline_refs[1]))
        elif txt.startswith("[3] {{TAILIEU_DECUONG_3}}") and len(outline_refs) >= 3:
            set_para_text_keep_style(p, str(outline_refs[2]))
        elif txt.startswith("[4] {{TAILIEU_DECUONG_4}}") and len(outline_refs) >= 4:
            set_para_text_keep_style(p, str(outline_refs[3]))

    # Cập nhật LỜI CẢM ƠN nếu có list ack_paras
    if ack_paras:
        ack_targets = []
        in_ack = False
        for el in list(body):
            if el.tag == qn("w:p"):
                t = "".join(x.text or "" for x in el.findall(".//w:t", NS)).strip()
                if t == "LỜI CẢM ƠN":
                    in_ack = True
                    continue
                if in_ack:
                    if t.startswith("Chúng em xin chân thành cảm ơn") or t.startswith("Hà Nội,") or t == "MỤC LỤC":
                        in_ack = False
                    elif t:
                        ack_targets.append(el)
        if ack_targets:
            tpl_p = ack_targets[0]
            for extra in ack_targets[1:]:
                body.remove(extra)
            set_para_text_keep_style(tpl_p, str(ack_paras[0]))
            idx = list(body).index(tpl_p)
            for offset, text in enumerate(ack_paras[1:], start=1):
                np = copy.deepcopy(tpl_p)
                set_para_text_keep_style(np, str(text))
                body.insert(idx + offset, np)

    # Cập nhật Bảng THUẬT NGỮ VIẾT TẮT
    abbrs = meta.get("abbreviations") or meta.get("thuat_ngu_viet_tat")
    if abbrs:
        for tbl in body.findall("w:tbl", NS):
            trs = tbl.findall("w:tr", NS)
            if not trs:
                continue
            hdr = "".join(t.text or "" for t in trs[0].findall(".//w:t", NS))
            if "Từ viết tắt" in hdr and "Tiếng Anh" in hdr and len(trs) >= 2:
                proto_row = copy.deepcopy(trs[1])
                for r in trs[1:]:
                    tbl.remove(r)
                for row_data in abbrs:
                    if len(row_data) < 3:
                        continue
                    nr = copy.deepcopy(proto_row)
                    tcs = nr.findall("w:tc", NS)
                    for ci in range(3):
                        set_para_text_keep_style(tcs[ci].findall("w:p", NS)[0], str(row_data[ci]))
                    tbl.append(nr)
                break

    # Cập nhật Bảng phân công công việc (Phụ lục 1) nếu YAML cung cấp work_breakdown
    wb = meta.get("work_breakdown") or meta.get("phan_cong")
    if isinstance(wb, list) and wb:
        for tbl in body.findall("w:tbl", NS):
            trs = tbl.findall("w:tr", NS)
            if not trs:
                continue
            hdr = "".join(t.text or "" for t in trs[0].findall(".//w:t", NS))
            if "Nội dung chi tiết" in hdr and "SV thực hiện" in hdr:
                # Thay nội dung các dòng nhiệm vụ 1..9 theo dữ liệu hoặc bỏ placeholder thừa
                flat_tasks = []
                for idx_w, item in enumerate(wb):
                    if isinstance(item, dict):
                        tasks = item.get("tasks") or item.get("cong_viec") or []
                        st_name = str(item.get("student") or item.get("sv") or sv1["name"])
                        ch_lbl = str(item.get("chapter") or item.get("chuong") or "")
                        for ti, tk in enumerate(tasks):
                            flat_tasks.append((ch_lbl if ti == 0 else "", str(tk), st_name if ti == 0 else ""))
                    else:
                        flat_tasks.append(("", str(item), ""))
                for r_idx in range(1, len(trs)):
                    tcs = trs[r_idx].findall("w:tc", NS)
                    if r_idx - 1 < len(flat_tasks) and len(tcs) >= 4:
                        ch_lbl, tk, st_n = flat_tasks[r_idx - 1]
                        if len(tcs) >= 5:
                            if ch_lbl:
                                set_para_text_keep_style(tcs[1].findall("w:p", NS)[0], ch_lbl)
                            set_para_text_keep_style(tcs[2].findall("w:p", NS)[0], tk)
                            if st_n:
                                set_para_text_keep_style(tcs[3].findall("w:p", NS)[0], st_n)
                        else:
                            set_para_text_keep_style(tcs[1].findall("w:p", NS)[0], tk)
                            if st_n:
                                set_para_text_keep_style(tcs[2].findall("w:p", NS)[0], st_n)
                    else:
                        # Xóa placeholder {{NHIEM_VU_*}} dư thừa
                        for tc in tcs:
                            t = "".join(x.text or "" for x in tc.findall(".//w:t", NS))
                            if "{{" in t:
                                set_para_text_keep_style(tc.findall("w:p", NS)[0], "")
                break

    # Cập nhật bảng phân công công việc Phụ lục 1 nếu có work_breakdown
    wb = meta.get("work_breakdown") or []
    if wb:
        wb_map = {f"{{{{NHIEM_VU_{idx}}}}}": str(val) for idx, val in enumerate(wb, start=1)}
        replace_tokens_in_tree(body, wb_map)

    # Cập nhật Quy tắc đạo đức nếu người dùng cung cấp riêng
    if isinstance(ethics_paras, list) and ethics_paras:
        eth_targets = []
        in_eth = False
        for el in list(body):
            if el.tag == qn("w:p"):
                t = "".join(x.text or "" for x in el.findall(".//w:t", NS)).strip()
                if "QUY TẮC ĐẠO ĐỨC" in t.upper():
                    in_eth = True
                    continue
                if in_eth:
                    if "LỜI MỞ ĐẦU" in t.upper():
                        break
                    if t:
                        eth_targets.append(el)
        if eth_targets:
            tpl_p = eth_targets[0]
            for extra in eth_targets[1:]:
                body.remove(extra)
            set_para_text_keep_style(tpl_p, str(ethics_paras[0]))
            idx = list(body).index(tpl_p)
            for offset, text in enumerate(ethics_paras[1:], start=1):
                np = copy.deepcopy(tpl_p)
                set_para_text_keep_style(np, str(text))
                body.insert(idx + offset, np)


def _apply_list_bullet(p, level=0, ordered=False):
    p.paragraph_format.left_indent = Cm(1.0 + 0.5 * level)
    p.paragraph_format.first_line_indent = Cm(-0.45)
    p.paragraph_format.space_before = Pt(3)
    p.paragraph_format.space_after = Pt(3)
    p.paragraph_format.line_spacing = 1.2
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY


def _append_data_table(doc, rows, proto_tbl):
    tbl_el = copy.deepcopy(proto_tbl)
    proto_hdr = copy.deepcopy(tbl_el.findall("w:tr", NS)[0])
    proto_row = copy.deepcopy(tbl_el.findall("w:tr", NS)[1])
    for tr in list(tbl_el.findall("w:tr", NS)):
        tbl_el.remove(tr)

    ncols = len(rows[0]) if rows else 1
    # Adjust cell count in proto rows to match ncols
    for pr in (proto_hdr, proto_row):
        tcs = pr.findall("w:tc", NS)
        while len(tcs) < ncols:
            pr.append(copy.deepcopy(tcs[-1]))
            tcs = pr.findall("w:tc", NS)
        for extra in tcs[ncols:]:
            pr.remove(extra)

    tblGrid = tbl_el.find("w:tblGrid", NS)
    if tblGrid is not None:
        gcols = tblGrid.findall("w:gridCol", NS)
        while len(gcols) < ncols:
            tblGrid.append(copy.deepcopy(gcols[-1]))
            gcols = tblGrid.findall("w:gridCol", NS)
        for extra in gcols[ncols:]:
            tblGrid.remove(extra)

    total_rows = len(rows)
    for r_i, row_vals in enumerate(rows):
        tr = copy.deepcopy(proto_hdr if r_i == 0 else proto_row)
        trPr = tr.find("w:trPr", NS)
        if trPr is None:
            trPr = OxmlElement("w:trPr")
            tr.insert(0, trPr)
        if trPr.find(qn("w:cantSplit")) is None:
            trPr.append(OxmlElement("w:cantSplit"))
        if r_i == 0 and trPr.find(qn("w:tblHeader")) is None:
            trPr.append(OxmlElement("w:tblHeader"))

        tcs = tr.findall("w:tc", NS)
        for c_i in range(ncols):
            val = str(row_vals[c_i]) if c_i < len(row_vals) else ""
            p_el = tcs[c_i].findall("w:p", NS)[0]
            # Giữ keepNext trên hàng 0..N-2 cho bảng gọn để không bị tách đôi qua trang
            pPr = p_el.find("w:pPr", NS)
            if pPr is None:
                pPr = OxmlElement("w:pPr")
                p_el.insert(0, pPr)
            kn = pPr.find(qn("w:keepNext"))
            if total_rows <= 18 and r_i < total_rows - 1:
                if kn is None:
                    pPr.append(OxmlElement("w:keepNext"))
            elif kn is not None:
                pPr.remove(kn)
            set_para_text_keep_style(p_el, val)
        tbl_el.append(tr)

    doc._body._body.append(tbl_el)


def _emit_blocks(doc, blocks, base_dir, proto_tbl, ch_num=1):
    pending_tcap = None
    ol_counter = 0
    fig_idx = 0
    tbl_idx = 0
    h2_idx = 0
    h3_idx = 0
    prev_kind = None
    for kind, *rest in blocks:
        if kind == "h":
            lvl, title = rest[0], rest[1].strip()
            clean_t = re.sub(r"^\d+(?:\.\d+)*\.?\s+", "", title)
            if lvl == 2:
                h2_idx += 1
                h3_idx = 0
                heading_txt = f"{ch_num}.{h2_idx}. {clean_t}"
                st_name = "Heading 2"
            else:
                if h2_idx == 0:
                    h2_idx = 1
                h3_idx += 1
                heading_txt = f"{ch_num}.{h2_idx}.{h3_idx}. {clean_t}"
                st_name = "Heading 3"
            p = doc.add_paragraph(heading_txt, style=st_name)
            p.paragraph_format.first_line_indent = Cm(0)
            p.paragraph_format.keep_with_next = True
            if prev_kind == "table":
                p.paragraph_format.space_before = Pt(10)
            ol_counter = 0
        elif kind == "p":
            txt = rest[0]
            p = doc.add_paragraph(style="Normal")
            p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
            p.paragraph_format.first_line_indent = Cm(1.0)
            p.paragraph_format.line_spacing = 1.2
            p.paragraph_format.space_before = Pt(3)
            p.paragraph_format.space_after = Pt(3)
            add_inline_runs(p, txt, base_size_pt=13)
            ol_counter = 0
        elif kind == "li":
            typ, lvl, txt = rest[0], rest[1], rest[2]
            p = doc.add_paragraph(style="Normal")
            _apply_list_bullet(p, level=lvl, ordered=(typ == "ol"))
            if typ == "ol":
                ol_counter += 1
                prefix = f"{ol_counter}. " if lvl == 0 else f"{chr(97 + ((ol_counter - 1) % 26))}) "
            else:
                prefix = "- " if lvl == 0 else "+ "
                ol_counter = 0
            r_pre = p.add_run(prefix)
            r_pre.font.name = "Times New Roman"
            r_pre.font.size = Pt(13)
            add_inline_runs(p, txt, base_size_pt=13)
        elif kind == "img":
            cap, path = rest[0], rest[1]
            full = path if os.path.isabs(path) else os.path.join(base_dir, path)
            p = doc.add_paragraph(style="Normal")
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p.paragraph_format.first_line_indent = Cm(0)
            p.paragraph_format.space_after = Pt(4)
            p.paragraph_format.keep_with_next = True
            if os.path.exists(full):
                w_cm, h_cm = MAX_IMG_W_CM, None
                try:
                    from PIL import Image
                    with Image.open(full) as im:
                        dpi_x, dpi_y = im.info.get("dpi") or (96, 96)
                        dpi_x = dpi_x or 96
                        dpi_y = dpi_y or 96
                        nat_w = im.width / dpi_x * 2.54
                        nat_h = im.height / dpi_y * 2.54
                        scale = min(1.0, MAX_IMG_W_CM / max(nat_w, 0.1), MAX_IMG_H_CM / max(nat_h, 0.1))
                        if nat_w < 10.5 and (nat_h * (10.5 / max(nat_w, 0.1))) <= MAX_IMG_H_CM:
                            scale = 10.5 / max(nat_w, 0.1)
                        w_cm = nat_w * scale
                        h_cm = nat_h * scale
                except Exception:
                    pass
                run = p.add_run()
                if h_cm:
                    run.add_picture(full, width=Cm(w_cm), height=Cm(h_cm))
                else:
                    run.add_picture(full, width=Cm(w_cm))
            else:
                r = p.add_run(f"[Chèn hình: {path}]")
                r.italic = True
                r.font.name = "Times New Roman"
                r.font.size = Pt(12)
            if cap:
                fig_idx += 1
                cap_clean = cap.strip()
                if not re.match(r"^Hình\s+\d+", cap_clean, re.I):
                    cap_clean = f"Hình {ch_num}.{fig_idx}. {cap_clean}"
                if not cap_clean.endswith("."):
                    cap_clean += "."
                cp = doc.add_paragraph(cap_clean, style="Hình")
                cp.paragraph_format.space_after = Pt(8)
            ol_counter = 0
        elif kind == "tcap":
            pending_tcap = rest[0]
        elif kind == "table":
            rows = rest[0]
            if pending_tcap:
                tbl_idx += 1
                cap_clean = pending_tcap.strip()
                if not re.match(r"^Bảng\s+\d+", cap_clean, re.I):
                    cap_clean = f"Bảng {ch_num}.{tbl_idx}. {cap_clean}"
                if not cap_clean.endswith("."):
                    cap_clean += "."
                cp = doc.add_paragraph(cap_clean, style="Bảng")
                cp.paragraph_format.keep_with_next = True
                pending_tcap = None
            _append_data_table(doc, rows, proto_tbl)
            ol_counter = 0
        prev_kind = kind
        prev_kind = kind
        prev_kind = kind


def _append_section_break(doc, hdr_rid, template_sect_pr):
    p = doc.add_paragraph()
    pPr = p._p.get_or_add_pPr()
    sp = copy.deepcopy(template_sect_pr)
    for old_hr in list(sp.findall("w:headerReference", NS)):
        sp.remove(old_hr)
    hr = OxmlElement("w:headerReference")
    hr.set(qn("w:type"), "default")
    hr.set(qn("r:id"), hdr_rid)
    sp.insert(0, hr)
    pPr.append(sp)


def build_doan(md_path, out_path, parse_fn, template_path=None):
    with open(md_path, encoding="utf-8") as f:
        meta, blocks = parse_fn(f.read())

    tpl = find_template(template_path)
    preface_blocks, chapters, conclusion_blocks, ref_blocks = _split_chapters(blocks)
    if not chapters:
        chapters = [{"num": 1, "title": "NỘI DUNG CHÍNH", "blocks": blocks}]

    buf, target_to_rid, ch_rids = _prepare_template_stream(tpl, meta, chapters)
    doc = Document(buf)
    _fill_front_matter(doc, meta, chapters)

    body = doc._body._body
    children = list(body)

    # Tìm mẫu bảng dữ liệu, mẫu dòng tài liệu tham khảo, mẫu sectPr chương, và điểm kết thúc LỜI MỞ ĐẦU
    proto_tbl = None
    proto_ref = None
    proto_ch_sect = None
    preface_h1_idx = None
    preface_sect_idx = None

    for idx, el in enumerate(children):
        if el.tag == qn("w:p"):
            txt = "".join(t.text or "" for t in el.findall(".//w:t", NS)).strip()
            ps = el.find("w:pPr/w:pStyle", NS)
            st = ps.get(qn("w:val")) if ps is not None else ""
            if txt == "LỜI MỞ ĐẦU" and st == "Heading1":
                preface_h1_idx = idx
            if preface_h1_idx is not None and preface_sect_idx is None and el.find("w:pPr/w:sectPr", NS) is not None:
                preface_sect_idx = idx
            if preface_sect_idx is not None and idx > preface_sect_idx:
                sp = el.find("w:pPr/w:sectPr", NS)
                if proto_ch_sect is None and sp is not None:
                    proto_ch_sect = copy.deepcopy(sp)
                if txt.startswith("1. ") and proto_ref is None:
                    proto_ref = copy.deepcopy(el)
        elif el.tag == qn("w:tbl") and preface_sect_idx is not None and idx > preface_sect_idx and proto_tbl is None:
            proto_tbl = copy.deepcopy(el)

    doc_sect_pr = copy.deepcopy(children[-1]) if children[-1].tag == qn("w:sectPr") else copy.deepcopy(proto_ch_sect)

    # Cập nhật LỜI MỞ ĐẦU từ YAML hoặc Markdown nếu có
    preface_texts = meta.get("preface") or [b[1] for b in preface_blocks if b[0] == "p"]
    if preface_h1_idx is not None and preface_sect_idx is not None:
        preface_sect_el = children[preface_sect_idx]
        if preface_texts:
            # Xóa đoạn mẫu giữa LỜI MỞ ĐẦU và preface_sect_el
            for el in children[preface_h1_idx + 1:preface_sect_idx]:
                body.remove(el)
            ins_pos = list(body).index(preface_sect_el)
            for off, pt_txt in enumerate(preface_texts):
                np = OxmlElement("w:p")
                pPr = OxmlElement("w:pPr")
                pSt = OxmlElement("w:pStyle")
                pSt.set(qn("w:val"), "Normal")
                pPr.append(pSt)
                np.append(pPr)
                body.insert(ins_pos + off, np)
                from docx.text.paragraph import Paragraph
                p_obj = Paragraph(np, doc._body)
                p_obj.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
                p_obj.paragraph_format.first_line_indent = Cm(1.0)
                p_obj.paragraph_format.line_spacing = 1.2
                p_obj.paragraph_format.space_before = Pt(3)
                p_obj.paragraph_format.space_after = Pt(3)
                add_inline_runs(p_obj, str(pt_txt), base_size_pt=13)

        # Xóa toàn bộ phần thân mẫu sau LỜI MỞ ĐẦU để dựng Chương 1..N + Kết luận + Tài liệu tham khảo mới
        after_start = list(body).index(preface_sect_el) + 1
        for el in list(body)[after_start:]:
            body.remove(el)

    base_dir = os.path.dirname(os.path.abspath(md_path))
    for i, ch in enumerate(chapters):
        doc.add_paragraph(f"CHƯƠNG {ch['num']}: {ch['title'].upper()}", style="Heading 1")
        _emit_blocks(doc, ch["blocks"], base_dir, proto_tbl, ch_num=ch["num"])
        _append_section_break(doc, ch_rids[i], proto_ch_sect)

    # Kết luận
    doc.add_paragraph("KẾT LUẬN", style="Heading 1")
    if conclusion_blocks:
        _emit_blocks(doc, conclusion_blocks, base_dir, proto_tbl)
    else:
        doc.add_paragraph("Tổng kết các kết quả đạt được của đồ án, hạn chế còn tồn tại và hướng phát triển.", style="Normal")
    _append_section_break(doc, target_to_rid["header12.xml"], proto_ch_sect)

    # Tài liệu tham khảo
    doc.add_paragraph("TÀI LIỆU THAM KHẢO", style="Heading 1")
    ref_items = []
    for rb in ref_blocks:
        if rb[0] == "p":
            ref_items.append(rb[1])
        elif rb[0] == "li":
            ref_items.append(rb[3])
    if not ref_items:
        ref_items = ["{{TAC_GIA_1}}, {{TEN_TAI_LIEU_1}}, {{NAM_1}}."]
    for idx_r, r_txt in enumerate(ref_items, start=1):
        clean_r = re.sub(r"^\s*(?:\[\d+\]|\d+\.)\s*", "", r_txt).strip()
        full_r = f"{idx_r}. {clean_r}"
        if proto_ref is not None:
            rp = copy.deepcopy(proto_ref)
            for r_old in list(rp.findall("w:r", NS)):
                rp.remove(r_old)
            from docx.text.paragraph import Paragraph
            body.append(rp)
            add_inline_runs(Paragraph(rp, doc._body), full_r, base_size_pt=13)
        else:
            p = doc.add_paragraph(style="Normal")
            p.paragraph_format.first_line_indent = Cm(-0.75)
            p.paragraph_format.left_indent = Cm(0.75)
            add_inline_runs(p, full_r, base_size_pt=13)

    # Đóng sectPr cuối (Tài liệu tham khảo)
    end_sp = copy.deepcopy(doc_sect_pr)
    for old_hr in list(end_sp.findall("w:headerReference", NS)):
        end_sp.remove(old_hr)
    hr_end = OxmlElement("w:headerReference")
    hr_end.set(qn("w:type"), "default")
    hr_end.set(qn("r:id"), target_to_rid["header13.xml"])
    end_sp.insert(0, hr_end)
    body.append(end_sp)

    doc.core_properties.title = str(meta.get("title") or meta.get("de_tai") or "Đồ án Tốt nghiệp PTIT")
    doc.save(out_path)
    return out_path
