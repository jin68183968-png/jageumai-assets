"""
공통 베이스 — ProgramLink 데이터클래스, SimpleCollector 기반 클래스.

포털별 수집기 (BizinfoCollector, KStartupCollector 등) 는
SimpleCollector 를 상속하여 list_programs / enrich_one 을 구현한다.
"""
from __future__ import annotations

import hashlib
import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import httpx


@dataclass
class ProgramLink:
    """공고 1건을 표현."""
    program_id: str
    title: str
    detail_url: str
    category: str = "기타"
    ministry: str = ""
    operator: str = ""
    apply_period: str = ""
    source: str = ""
    attachments: list[dict[str, Any]] = field(default_factory=list)
    raw: dict[str, Any] = field(default_factory=dict)


class SimpleCollector:
    """포털별 수집기 기반 클래스."""

    def __init__(
        self,
        source: str,
        output_root: Path,
        *,
        crawl_delay: float = 4.0,
        timeout: float = 30.0,
    ):
        self.source = source
        self.output_root = Path(output_root)
        self.crawl_delay = crawl_delay
        self.docs_dir = self.output_root / "docs" / source
        self.docs_dir.mkdir(parents=True, exist_ok=True)
        self._client = httpx.AsyncClient(
            timeout=timeout,
            follow_redirects=True,
            headers={
                "User-Agent": (
                    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
                    "AppleWebKit/537.36 (KHTML, like Gecko) "
                    "Chrome/120.0.0.0 Safari/537.36"
                ),
            },
        )

    async def close(self) -> None:
        await self._client.aclose()

    async def get(self, url: str, *, referer: str | None = None) -> httpx.Response:
        headers = {}
        if referer:
            headers["Referer"] = referer
        r = await self._client.get(url, headers=headers)
        r.raise_for_status()
        return r

    # ---------------- 하위 클래스 구현 ----------------
    async def list_programs(self, *args, **kwargs) -> list[ProgramLink]:
        raise NotImplementedError

    async def enrich_one(self, program: ProgramLink, *, download_files: bool = True) -> None:
        raise NotImplementedError

    # ---------------- 다운로드 + HWP 자동 변환 ----------------
    @staticmethod
    def _guess_ext(r: httpx.Response, filename_hint: str) -> str:
        cd = r.headers.get("content-disposition", "")
        m = re.search(r'filename\*?=(?:UTF-8\'\')?"?([^";]+)"?', cd, re.I)
        if m:
            name = m.group(1)
            ext = Path(name).suffix.lower().lstrip(".")
            if ext:
                return ext
        ext = Path(filename_hint).suffix.lower().lstrip(".")
        if ext:
            return ext
        ct = r.headers.get("content-type", "").split(";")[0].strip().lower()
        mapping = {
            "application/pdf": "pdf",
            "application/x-hwp": "hwp",
            "application/haansofthwp": "hwp",
            "application/vnd.hancom.hwp": "hwp",
            "application/hwp+zip": "hwpx",
            "application/vnd.hancom.hwpx": "hwpx",
            "application/zip": "zip",
            "application/msword": "doc",
            "application/vnd.openxmlformats-officedocument.wordprocessingml.document": "docx",
            "application/vnd.ms-excel": "xls",
            "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet": "xlsx",
        }
        return mapping.get(ct, "bin")

    async def download(
        self,
        url: str,
        category: str,
        filename_hint: str,
        *,
        referer: str | None = None,
        convert_hwp: bool = True,
    ) -> dict | None:
        from .hwp_converter import convert_to_md_file, SUPPORTED as HWP_EXTS

        try:
            r = await self.get(url, referer=referer)
        except Exception as e:
            return {"name": filename_hint, "url": url, "error": str(e)}

        ext = self._guess_ext(r, filename_hint)
        safe = re.sub(r"[^\w가-힣.-]+", "_", filename_hint)[:120] or "file"
        stem = Path(safe).stem
        h = hashlib.sha256(r.content).hexdigest()[:8]
        out_dir = self.docs_dir / category
        out_dir.mkdir(parents=True, exist_ok=True)
        out_path = out_dir / f"{stem}_{h}.{ext}"
        out_path.write_bytes(r.content)

        info: dict[str, Any] = {
            "name": filename_hint,
            "url": url,
            "local_path": str(out_path),
            "ext": ext,
            "bytes": len(r.content),
        }

        # HWP/HWPX → MD 자동 변환
        if convert_hwp and f".{ext}" in HWP_EXTS:
            md_path = out_dir / f"{stem}_{h}.md"
            if convert_to_md_file(out_path, md_path, title_hint=filename_hint):
                info["text_md_path"] = str(md_path)
                info["text_md_bytes"] = md_path.stat().st_size
            else:
                info["convert_failed"] = True

        return info
