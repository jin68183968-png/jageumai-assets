"""
output/drive_ready/ 폴더를 Google Drive의 지정 폴더로 동기화 업로드.
최초 실행 시 OAuth 브라우저 인증. 이후 token.json 캐시.
"""
from __future__ import annotations

import mimetypes
from pathlib import Path

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload

SCOPES = ["https://www.googleapis.com/auth/drive.file"]  # 앱이 만든 파일만 접근


def _service(creds_path: Path = Path("client_secret.json"),
             token_path: Path = Path("token.json")):
    creds = None
    if token_path.exists():
        creds = Credentials.from_authorized_user_file(str(token_path), SCOPES)
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            flow = InstalledAppFlow.from_client_secrets_file(str(creds_path), SCOPES)
            creds = flow.run_local_server(port=0)
        token_path.write_text(creds.to_json(), encoding="utf-8")
    return build("drive", "v3", credentials=creds)


def _ensure_folder(svc, name: str, parent_id: str | None = None) -> str:
    """같은 이름 폴더가 있으면 재사용, 없으면 생성. 폴더 ID 반환."""
    q = [f"mimeType='application/vnd.google-apps.folder'",
         f"name='{name}'", "trashed=false"]
    if parent_id:
        q.append(f"'{parent_id}' in parents")
    res = svc.files().list(q=" and ".join(q), fields="files(id,name)",
                           pageSize=10).execute()
    items = res.get("files", [])
    if items:
        return items[0]["id"]
    meta = {"name": name, "mimeType": "application/vnd.google-apps.folder"}
    if parent_id:
        meta["parents"] = [parent_id]
    f = svc.files().create(body=meta, fields="id").execute()
    return f["id"]


def _find_file(svc, name: str, parent_id: str) -> str | None:
    res = svc.files().list(
        q=f"name='{name}' and '{parent_id}' in parents and trashed=false",
        fields="files(id,name)", pageSize=5,
    ).execute()
    items = res.get("files", [])
    return items[0]["id"] if items else None


def _upload_or_update(svc, local: Path, parent_id: str):
    mime, _ = mimetypes.guess_type(local.name)
    mime = mime or "text/plain"
    existing = _find_file(svc, local.name, parent_id)
    media = MediaFileUpload(str(local), mimetype=mime, resumable=False)
    if existing:
        svc.files().update(fileId=existing, media_body=media).execute()
        return "updated"
    svc.files().create(
        body={"name": local.name, "parents": [parent_id]},
        media_body=media, fields="id",
    ).execute()
    return "created"


def sync_folder(
    local_root: Path,
    drive_folder_name: str,
    *,
    parent_id: str | None = None,
    creds_path: Path = Path("client_secret.json"),
    token_path: Path = Path("token.json"),
    include_ext: set[str] = {".md", ".txt", ".pdf"},
) -> dict:
    """
    local_root 하위 트리를 그대로 Drive에 복제.
    - 폴더 구조 보존 (최상위부터 재귀)
    - include_ext 확장자만 업로드 (HWP 원본은 스킵; 텍스트 MD만)
    - 동명 파일 있으면 update, 없으면 create
    """
    svc = _service(creds_path, token_path)
    root_id = _ensure_folder(svc, drive_folder_name, parent_id)

    stats = {"created": 0, "updated": 0, "skipped": 0, "folders": 0}

    def walk(local_dir: Path, drive_parent_id: str):
        for entry in sorted(local_dir.iterdir()):
            if entry.is_dir():
                sub_id = _ensure_folder(svc, entry.name, drive_parent_id)
                stats["folders"] += 1
                walk(entry, sub_id)
            elif entry.is_file():
                if entry.suffix.lower() not in include_ext:
                    stats["skipped"] += 1
                    continue
                action = _upload_or_update(svc, entry, drive_parent_id)
                stats[action] += 1

    walk(local_root, root_id)
    stats["drive_folder_id"] = root_id
    stats["drive_url"] = f"https://drive.google.com/drive/folders/{root_id}"
    return stats
