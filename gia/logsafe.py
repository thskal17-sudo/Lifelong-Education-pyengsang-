"""로그·수집 기록에서 국내 중계 주소(KR_PROXY_URL)의 아이디·비밀번호를 가린다.

중계 주소는 http://아이디:비밀번호@IP:포트 형태다. GitHub 의 비밀값 가리기는 등록한
문자열과 똑같을 때만 가리므로, 오류 문구에 조금 다른 꼴로 섞이면 공개 저장소의 Actions
로그에 그대로 실린다. 경남 저장소의 gia/logsafe.py 와 같은 장치다.
"""
from __future__ import annotations

import logging
import os
import re
from urllib.parse import quote

# 호스트는 남겨 둬야 어느 경로로 나갔는지 로그에서 확인할 수 있으므로 사용자 정보만 가린다
_URL_USERINFO = re.compile(r"(?i)\b([a-z][a-z0-9+.-]*://)[^/\s:@]+:[^/\s@]+@")
SECRET_ENVS = ("KR_PROXY_URL",)


def redact(text: str) -> str:
    text = _URL_USERINFO.sub(r"\1***:***@", text)
    for name in SECRET_ENVS:
        v = (os.environ.get(name) or "").strip()
        if len(v) >= 8:
            for form in {v, quote(v, safe=""), quote(v)}:
                text = text.replace(form, "***")
    return text


class RedactFilter(logging.Filter):
    def filter(self, record: logging.LogRecord) -> bool:
        msg = record.getMessage()
        clean = redact(msg)
        if clean != msg:
            record.msg, record.args = clean, None
        return True


def install() -> None:
    """루트 핸들러 전부에 건다. 다른 모듈의 로거(httpx 등)도 루트 핸들러를 거친다."""
    for h in logging.getLogger().handlers:
        if not any(isinstance(f, RedactFilter) for f in h.filters):
            h.addFilter(RedactFilter())
