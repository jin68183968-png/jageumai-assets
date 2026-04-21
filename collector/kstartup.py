"""
K-Startup (k-startup.go.kr) 수집기 — 스켈레톤.

실제 list_programs / enrich_one 은 포털 HTML 구조에 맞춰 구현해야 한다.
run.py 임포트 깨짐 방지용 최소 구현.
"""
from __future__ import annotations

from .base import ProgramLink, SimpleCollector


class KStartupCollector(SimpleCollector):
    async def list_programs(
        self,
        *,
        max_pages: int = 5,
        category_name: str = "창업",
    ) -> list[ProgramLink]:
        raise NotImplementedError(
            "KStartupCollector.list_programs 는 포털 HTML 구조에 맞춰 구현 필요"
        )

    async def enrich_one(
        self,
        program: ProgramLink,
        *,
        download_files: bool = True,
    ) -> None:
        raise NotImplementedError(
            "KStartupCollector.enrich_one 는 상세 페이지 파싱 + 첨부 수집 구현 필요"
        )
