"""
HWP / HWPX → plain text 변환.
우선순위:
  1) hwp5txt (pyhwp 패키지) — HWP 5 이진 포맷
  2) HWPX 직접 파싱 (zip + xml) — HWPX 신형
  3) LibreOffice headless (soffice --convert-to txt) — 폴백
실패 시 None 반환 (호출측에서 "변환 실패" 플래그 처리).
"""
from __future__ import annotations

import re
import shutil
import subprocess
import tempfile
import zipfile
from pathlib import Path
from xml.etree import ElementTree as ET


SUPPORTED = {".hwp", ".hwpx"}


def convert(path: Path) -> str | None:
    p = Path(path)
    if p.suffix.lower() not in SUPPORTED:
        return None
    # 1차: HWPX는 직접 파싱이 가장 빠르고 안정적
    if p.suffix.lower() == ".hwpx":
        text = _hwpx_to_text(p)
        if text:
            return _postprocess(text)
    # 2차: hwp5txt
    text = _hwp5txt(p)
    if text:
        return _postprocess(text)
    # 3차: LibreOffice
    text = _libreoffice_convert(p)
    if text:
        return _postprocess(text)
    return None


# ---------------- HWPX 직접 파싱 ----------------
# HWPX는 OOXML과 유사한 zip+xml. Contents/section*.xml 에 본문이 있음.
HWPX_NS = {"hp": "http://www.hancom.co.kr/hwpml/2011/paragraph"}

def _hwpx_to_text(path: Path) -> str | None:
    try:
        with zipfile.ZipFile(path) as z:
            sections = sorted(
                n for n in z.namelist()
                if n.startswith("Contents/section") and n.endswith(".xml")
            )
            if not sections:
                return None
            parts = []
            for name in sections:
                xml = z.read(name)
                try:
                    root = ET.fromstring(xml)
                except ET.ParseError:
                    continue
                # 네임스페이스 꼬임 대응 — 태그 이름 끝으로 매칭
                for el in root.iter():
                    tag = el.tag.split("}")[-1]
                    if tag == "t" and el.text:                # <hp:t> 텍스트런
                        parts.append(el.text)
                    elif tag == "p":                          # 문단 경계
                        parts.append("\n")
            out = "".join(parts)
            return out if out.strip() else None
    except Exception:
        return None


# ---------------- hwp5txt (pyhwp) ----------------
def _hwp5txt(path: Path) -> str | None:
    exe = shutil.which("hwp5txt")
    if not exe:
        return None
    try:
        r = subprocess.run(
            [exe, str(path)],
            capture_output=True, text=True, timeout=60,
        )
        if r.returncode == 0 and r.stdout.strip():
            return r.stdout
    except Exception:
        return None
    return None


# ---------------- LibreOffice headless ----------------
def _libreoffice_convert(path: Path) -> str | None:
    exe = shutil.which("soffice") or shutil.which("libreoffice")
    if not exe:
        return None
    with tempfile.TemporaryDirectory() as td:
        try:
            subprocess.run(
                [exe, "--headless", "--convert-to",
                 "txt:Text (encoded):UTF8", "--outdir", td, str(path)],
                capture_output=True, timeout=120, check=False,
            )
            out_txt = Path(td) / (path.stem + ".txt")
            if out_txt.exists():
                return out_txt.read_text(encoding="utf-8", errors="replace")
        except Exception:
            return None
    return None


# ---------------- 후처리 ----------------
_WS = re.compile(r"[ \t]+")
_BLANK = re.compile(r"\n{3,}")

def _postprocess(text: str) -> str:
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    text = _WS.sub(" ", text)
    text = _BLANK.sub("\n\n", text)
    return text.strip()


def convert_to_md_file(src: Path, dest_md: Path, title_hint: str = "") -> bool:
    """변환된 텍스트를 MD 파일로 저장. 성공 True."""
    text = convert(src)
    if not text:
        return False
    dest_md.parent.mkdir(parents=True, exist_ok=True)
    header = [
        f"# {title_hint or src.stem}",
        "",
        f"> 원본: `{src.name}` ({src.suffix[1:].upper()} → TXT 자동 변환)",
        f"> 크기: {src.stat().st_size:,} bytes",
        "",
        "---",
        "",
    ]
    dest_md.write_text("\n".join(header) + text, encoding="utf-8")
    return True
