import asyncio
import json
from pathlib import Path

import typer
import yaml
from rich.console import Console
from rich.table import Table

from collector.base import ProgramLink
from collector.bizinfo import BizinfoCollector
from collector.kstartup import KStartupCollector
from collector.packager import package_for_notebooklm
from collector.drive_uploader import sync_folder

app = typer.Typer(add_completion=False)
console = Console()
OUTPUT = Path("./output")
CONFIG = yaml.safe_load(Path("config/sources.yaml").read_text(encoding="utf-8"))

COLLECTORS = {
    "bizinfo": BizinfoCollector,
    "kstartup": KStartupCollector,
    # kosmes, work24, keit_kiat, vouchers, local_tp 동일 패턴으로 추가
}


@app.command()
def collect(
    source: str = typer.Option(..., "-s"),
    category: str = typer.Option("", "-c"),
    pages: int = typer.Option(5, "-p"),
    download: bool = typer.Option(True),
    convert_hwp: bool = typer.Option(True, help="HWP/HWPX → MD 자동 변환"),
    enrich: bool = typer.Option(True),
):
    """포털에서 공고 수집 → output/raw/{source}_programs.jsonl 누적"""
    async def _run():
        cls = COLLECTORS[source]
        cfg = CONFIG["sources"][source]
        c = cls(source, OUTPUT, crawl_delay=cfg.get("crawl_delay", 4.0))
        try:
            if source == "bizinfo" and category:
                cat_name = cfg["categories"].get(category, "기타")
                progs = await c.list_programs(category_code=category, category_name=cat_name, max_pages=pages)
            else:
                progs = await c.list_programs(max_pages=pages, category_name=cfg.get("category_default", "기타"))
            console.log(f"[green]목록 {len(progs)}건")

            if enrich:
                for i, p in enumerate(progs, 1):
                    try:
                        # enrich_one 내부의 download 호출에 convert_hwp 전달되도록 base.py 조정
                        await c.enrich_one(p, download_files=download)
                        hwp_cnt = sum(1 for a in p.attachments if a.get("text_md_path"))
                        console.log(f"  [{i}/{len(progs)}] {p.title[:40]} (첨부 {len(p.attachments)}, HWP변환 {hwp_cnt})")
                    except Exception as e:
                        console.log(f"  [red]{i}: {e}")

            from dataclasses import asdict
            jl = OUTPUT / "raw" / f"{source}_programs.jsonl"
            jl.parent.mkdir(parents=True, exist_ok=True)
            with jl.open("a", encoding="utf-8") as f:
                for p in progs:
                    f.write(json.dumps(asdict(p), ensure_ascii=False) + "\n")
        finally:
            await c.close()
    asyncio.run(_run())


@app.command()
def package(
    inline: bool = typer.Option(True, "--inline/--no-inline", help="HWP 변환 텍스트를 MD에 인라인"),
    inline_max: int = typer.Option(15000, help="공고 1건당 인라인 첨부 텍스트 최대 글자"),
):
    """통합 MD 생성 + drive_ready 트리 구성"""
    progs: list[ProgramLink] = []
    for jl in (OUTPUT / "raw").glob("*_programs.jsonl"):
        for line in jl.read_text(encoding="utf-8").splitlines():
            if line.strip():
                progs.append(ProgramLink(**json.loads(line)))

    res = package_for_notebooklm(
        progs, OUTPUT,
        inline_attachment_text=inline,
        inline_max_chars_per_program=inline_max,
    )

    t = Table(title="NotebookLM 패키지")
    t.add_column("항목"); t.add_column("값", justify="right")
    t.add_row("사업 수", f"{res['total_programs']:,}")
    t.add_row("첨부 수", f"{res['total_attachments']:,}")
    t.add_row("HWP 변환 성공", f"{res['hwp_converted']:,}")
    t.add_row("통합 MD 파일", f"{res['chunks']}개 (총 {res['total_chars']:,}자)")
    t.add_row("드라이브 루트", res["drive_root"])
    console.print(t)
    for f in res["unified_files"]:
        console.print(f"  · {f}")


@app.command()
def upload_drive(
    folder: str = typer.Option("자금AI_KB_2026"),
    parent_id: str = typer.Option("", help="부모 폴더 ID (없으면 My Drive 최상단)"),
):
    """output/drive_ready 전체를 Google Drive에 동기화 업로드"""
    local = OUTPUT / "drive_ready"
    if not local.exists():
        console.print("[red]먼저 `run.py package` 를 실행하세요")
        raise typer.Exit(1)

    console.log(f"Drive 업로드 시작 → 폴더: {folder}")
    stats = sync_folder(
        local, folder,
        parent_id=parent_id or None,
        include_ext={".md", ".txt"},      # HWP/PDF 원본 제외, 텍스트만
    )
    t = Table(title="Drive 동기화 완료")
    t.add_column("키"); t.add_column("값")
    for k, v in stats.items():
        t.add_row(k, str(v))
    console.print(t)
    console.print(f"\n[bold green]NotebookLM에서 이 폴더를 소스로 연결하세요:")
    console.print(f"[blue]{stats['drive_url']}")


@app.command()
def full(pages: int = typer.Option(3), folder: str = typer.Option("자금AI_KB_2026")):
    """수집 → 패키징 → 드라이브 업로드 올인원"""
    import subprocess, sys
    for s in ["bizinfo", "kstartup"]:
        subprocess.run([sys.executable, "run.py", "collect", "-s", s, "-p", str(pages)])
    subprocess.run([sys.executable, "run.py", "package"])
    subprocess.run([sys.executable, "run.py", "upload_drive", "--folder", folder])


if __name__ == "__main__":
    app()
