"""
NotebookLM Pro 통합 패키저.

- 전체 공고를 `ALL_PROGRAMS.md` 하나로 합친다.
- 45만 자 초과 시 `_part2.md`, `_part3.md` ... 로 자동 분할.
- 카테고리별 개별 공고 MD 는 `output/drive_ready/<카테고리>/` 에 생성.
- HWP 변환 텍스트를 `<details>` 블록으로 인라인 삽입.
"""
from __future__ import annotations

import re
from collections import defaultdict
from datetime import datetime
from pathlib import Path
from typing import Iterable

from .base import ProgramLink

# NotebookLM Pro 소스당 한도 (안전마진 고려)
SOURCE_CHAR_LIMIT = 450_000


def package_for_notebooklm(
    programs: Iterable[ProgramLink],
    output_root: Path,
    *,
    inline_attachment_text: bool = True,
    inline_max_chars_per_program: int = 15_000,
) -> dict:
    """
    통합 버전 산출물:
      output/notebooklm/
        ALL_PROGRAMS.md         (전체 통합; 45만 자 초과 시 _part2, _part3 분할)
        urls.txt                (공고 URL 플레인 덤프 — 백업용)
        upload_guide.md
    각 공고 블록에:
      - 공고 메타 (제목/기관/기간/URL)
      - 첨부 링크 (local_path 또는 url)
      - HWP 변환 텍스트 (inline_attachment_text=True일 때)
    """
    nb_dir = output_root / "notebooklm"
    nb_dir.mkdir(parents=True, exist_ok=True)

    programs = list(programs)
    by_cat: dict[str, list[ProgramLink]] = defaultdict(list)
    for p in programs:
        by_cat[p.category or "기타"].append(p)

    # ---- 통합 MD 빌드 (카테고리 순서 고정) ----
    cat_order = ["금융", "기술R&D", "인력", "수출", "내수", "창업", "경영", "기타"]
    cats = [c for c in cat_order if c in by_cat] + [c for c in by_cat if c not in cat_order]

    header = [
        "# 자금AI · 2026 제조업 중소기업 지원사업 통합 지식베이스",
        "",
        f"- 생성: {datetime.now():%Y-%m-%d %H:%M}",
        f"- 사업 총수: **{len(programs):,}건**",
        f"- 첨부 문서 총수: **{sum(len(p.attachments) for p in programs):,}건**",
        f"- 수집 출처: 기업마당 / K-Startup / 중진공 / KEIT / KIAT / 바우처 5종 / 지자체 TP 17",
        "",
        "## 카테고리별 사업 수",
        "",
    ]
    for c in cats:
        header.append(f"- **{c}**: {len(by_cat[c])}건")
    header += ["", "---", ""]

    # ---- 공고별 블록 생성 (재사용 가능한 함수) ----
    def render_program(p: ProgramLink) -> str:
        lines = [f"### [{p.category}] {p.title}"]
        lines.append("")
        meta = []
        if p.ministry:  meta.append(f"주관 **{p.ministry}**")
        if p.operator:  meta.append(f"시행 **{p.operator}**")
        if meta:
            lines.append(" / ".join(meta))
        if p.apply_period:
            lines.append(f"신청기간: `{p.apply_period}`")
        lines.append(f"공고 원문: <{p.detail_url}>")
        lines.append("")

        # 첨부 목록
        if p.attachments:
            lines.append("**첨부파일**")
            for a in p.attachments:
                name = a.get("name") or "파일"
                if a.get("url"):
                    lines.append(f"- [{name}]({a['url']}) ({a.get('ext','?')}, {a.get('bytes',0):,} bytes)")
                else:
                    lines.append(f"- {name}")
            lines.append("")

        # HWP 변환 텍스트 인라인
        if inline_attachment_text:
            for a in p.attachments:
                md_path = a.get("text_md_path")
                if not md_path or not Path(md_path).exists():
                    continue
                try:
                    txt = Path(md_path).read_text(encoding="utf-8")
                except Exception:
                    continue
                # 공고 1건당 첨부 텍스트 인라인 총량 상한
                if len(txt) > inline_max_chars_per_program:
                    txt = txt[:inline_max_chars_per_program] + "\n\n...(이하 생략 — 원본 파일 참조)"
                lines.append(f"<details><summary>첨부 원문: {a['name']}</summary>")
                lines.append("")
                lines.append("```text")
                lines.append(txt)
                lines.append("```")
                lines.append("</details>")
                lines.append("")

        lines.append("---")
        lines.append("")
        return "\n".join(lines)

    # ---- 카테고리 섹션 조립 + 분할 ----
    body_parts = ["\n".join(header)]
    for c in cats:
        body_parts.append(f"\n# {c}\n")
        body_parts.append(f"_{len(by_cat[c])}건_\n\n")
        for p in by_cat[c]:
            body_parts.append(render_program(p))

    full_md = "".join(body_parts)

    # 45만 자 기준 분할
    chunks = _split_by_char_limit(full_md, SOURCE_CHAR_LIMIT)
    written = []
    if len(chunks) == 1:
        fp = nb_dir / "ALL_PROGRAMS.md"
        fp.write_text(chunks[0], encoding="utf-8")
        written.append(fp)
    else:
        for i, chunk in enumerate(chunks, 1):
            fp = nb_dir / f"ALL_PROGRAMS_part{i}.md"
            # 각 파트에 동일 헤더 프리펜드
            if i > 1:
                chunk = f"# 자금AI · 2026 통합 지식베이스 (part {i}/{len(chunks)})\n\n" + chunk
            fp.write_text(chunk, encoding="utf-8")
            written.append(fp)

    # ---- 백업: URL 덤프 ----
    urls_fp = nb_dir / "urls.txt"
    with urls_fp.open("w", encoding="utf-8") as f:
        f.write(f"# 공고 URL 전체 덤프 ({len(programs)}건) · {datetime.now():%Y-%m-%d}\n\n")
        for p in programs:
            f.write(f"{p.detail_url}\n")

    # ---- 업로드 가이드 ----
    (nb_dir / "upload_guide.md").write_text(GUIDE_PRO, encoding="utf-8")

    # ---- Drive용 개별 파일 트리 (경로 B) ----
    drive_root = output_root / "drive_ready"
    drive_root.mkdir(parents=True, exist_ok=True)
    # 통합 MD도 드라이브 루트에 복사
    for fp in written:
        (drive_root / fp.name).write_text(fp.read_text(encoding="utf-8"), encoding="utf-8")
    # 카테고리별 개별 공고 MD (드라이브 폴더 연결 시 인용 정확도 ↑)
    for c in cats:
        cdir = drive_root / c
        cdir.mkdir(exist_ok=True)
        for p in by_cat[c]:
            md = cdir / f"{_safe_filename(p.program_id + '_' + p.title)}.md"
            md.write_text(render_program(p), encoding="utf-8")

    return {
        "unified_files": [str(x) for x in written],
        "total_chars": sum(len(c) for c in chunks),
        "chunks": len(chunks),
        "urls_file": str(urls_fp),
        "drive_root": str(drive_root),
        "total_programs": len(programs),
        "total_attachments": sum(len(p.attachments) for p in programs),
        "hwp_converted": sum(
            1 for p in programs for a in p.attachments if a.get("text_md_path")
        ),
    }


def _split_by_char_limit(text: str, limit: int) -> list[str]:
    """카테고리(`# `) 경계를 최대한 존중하며 분할."""
    if len(text) <= limit:
        return [text]
    chunks, buf = [], ""
    for block in text.split("\n# "):
        block = ("# " + block) if chunks or block.startswith("# ") else block
        if len(buf) + len(block) > limit and buf:
            chunks.append(buf)
            buf = block
        else:
            buf += ("\n" if buf else "") + block
    if buf:
        chunks.append(buf)
    # 만약 한 블록이 limit 초과하면 강제 분할
    out = []
    for c in chunks:
        while len(c) > limit:
            cut = c.rfind("\n---\n", 0, limit)
            if cut < limit // 2:
                cut = limit
            out.append(c[:cut])
            c = c[cut:]
        out.append(c)
    return out


def _safe_filename(s: str) -> str:
    return re.sub(r"[^\w가-힣.-]+", "_", s)[:120]


GUIDE_PRO = """# NotebookLM Pro 업로드 가이드

## 경로 A: 단일 MD 직접 업로드 (가장 빠름)
1. NotebookLM Pro에서 새 노트북 생성
2. `+ 소스 추가` → `파일 업로드` → `output/notebooklm/ALL_PROGRAMS.md` 선택
3. 분할된 경우 `ALL_PROGRAMS_part1.md`, `_part2.md` ... 전부 업로드 (Pro는 소스 300개 한도)
4. 즉시 질의 가능. HWP 변환 텍스트가 `<details>` 블록으로 인라인되어 있음

## 경로 B: Google Drive 폴더 연결 (권장, 주간 갱신 자동화)
1. `output/drive_ready/` 폴더를 Google Drive에 업로드
   - 수동: 드라이브 웹에서 폴더 드래그
   - 자동: `python run.py upload_drive --folder "자금AI_KB_2026"` 실행
2. NotebookLM에서 `+ 소스 추가` → `Google Drive` → 해당 폴더 선택
3. 폴더 내 파일 전부 개별 소스로 등록됨 (Pro 한도 300개)
   - `ALL_PROGRAMS.md` 통합본
   - `금융/`, `기술R&D/` 등 카테고리별 개별 공고 MD
4. 주간 재수집 시 `run.py upload_drive --folder "자금AI_KB_2026"` 재실행 → Drive 자동 덮어쓰기 → NotebookLM 소스 자동 최신화

## HWP 변환 결과 확인
- 각 공고 블록 내 `<details>` 안에 HWP 원문 텍스트
- 변환 실패한 파일: MD에 `(변환 실패)` 표시, 원본 PDF/HWP URL만 남음
- 변환 실패율 높으면 `libreoffice` 설치 여부 확인: `which soffice`

## Pro 한도 관리
- 소스당 **최대 500,000자** (안전마진 45만자로 분할)
- 소스 수 **최대 300개**
- 경로 A 분할 파일 3개 + 경로 B 폴더 연결(폴더 내 파일은 소스 1개로 카운트됨) → 실질 무한 확장 가능

## 권장
- **1차 업로드**: 경로 A 분할본 (`ALL_PROGRAMS_part*.md`) 3개 — 전체 통합 질의용
- **2차 보강**: 경로 B 드라이브 폴더 연결 — 개별 공고 정밀 인용용
- 두 경로 병행해도 소스 10개 이내 사용 → Pro 한도 대비 충분
"""
