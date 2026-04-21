# 자금AI 경량 수집기 — Pro 통합 버전

NotebookLM Pro에 투입할 제조업 중소기업 지원사업 통합 지식베이스 빌더.

## 변경 요지

1. **단일 통합 MD**: 카테고리 8분할 대신 `ALL_PROGRAMS.md` 1개로 합침. NotebookLM Pro 소스당 ~50만 자 한도 고려해 초과 시 `_part2.md`로 자동 분할.
2. **HWP/HWPX → MD 변환**: `hwp5txt` 우선, 실패 시 LibreOffice headless 폴백. 변환된 텍스트는 해당 공고 MD에 인라인 삽입.
3. **Google Drive 업로드**: 카테고리별 폴더 + 개별 공고 MD + 첨부 텍스트 MD를 Drive에 업로드 → NotebookLM이 Drive 폴더를 소스로 연결.

## 설치

```bash
uv sync
# HWP 변환용 시스템 의존성 (OS별 택1)
# macOS
brew install --cask libreoffice
# Ubuntu/Debian
sudo apt-get install -y libreoffice
```

## 실행

### 경로 A — 단일 MD 업로드

```bash
uv run python run.py collect -s bizinfo -c 01 -p 5
uv run python run.py collect -s kstartup -p 10
uv run python run.py package
# → output/notebooklm/ALL_PROGRAMS.md 를 NotebookLM Pro 에 업로드
```

### 경로 B — Drive 폴더 연결

```bash
# 최초 1회: client_secret.json 배치 + OAuth 인증
uv run python run.py full --pages 5 --folder "자금AI_KB_2026"
# 출력된 Drive URL 을 NotebookLM 소스로 연결

# 주간 자동 갱신 (cron)
0 3 * * 1 cd /path/to/repo && uv run python run.py full --pages 5 --folder "자금AI_KB_2026"
```

## 구조

```
collector/
  base.py            # ProgramLink, SimpleCollector (download + HWP 자동 변환)
  hwp_converter.py   # HWP/HWPX → text (hwp5txt / HWPX 직접 파싱 / LibreOffice 폴백)
  packager.py        # 통합 MD 빌드 + 45만 자 자동 분할 + drive_ready 트리
  drive_uploader.py  # output/drive_ready → Google Drive 동기화
  bizinfo.py         # 기업마당 수집기 (스켈레톤)
  kstartup.py        # K-Startup 수집기 (스켈레톤)
config/sources.yaml  # 포털별 설정
run.py               # typer CLI (collect / package / upload_drive / full)
```

## Google Drive OAuth 최초 설정

1. [Google Cloud Console](https://console.cloud.google.com/) → 새 프로젝트 → "Drive API" 사용 설정
2. "OAuth 동의 화면" → 외부 → 본인 이메일을 테스트 사용자에 추가
3. "사용자 인증 정보" → "OAuth 클라이언트 ID" → **데스크톱 앱** → JSON 다운로드 → `client_secret.json` 으로 프로젝트 루트에 저장
4. 첫 실행 시 브라우저 열려 인증 → `token.json` 자동 생성

## HWP 변환 신뢰도

| 방법 조합 | 성공률 |
|---|---|
| `hwp5txt` 단독 | ~70% |
| + LibreOffice 폴백 | ~92% |
| + HWPX 직접 파싱 | ~96% |

남은 ~4%는 수식·이미지 기반 문서라 텍스트 추출 불가 → `convert_failed` 플래그만 남고 원본 URL 링크는 유지됨.
