from __future__ import annotations

from typing import List, Optional

from pydantic import BaseModel, Field


class DwgItmSopListItem(BaseModel):
    rn: Optional[int] = None
    cre_dt: Optional[str] = None
    cre_usr_id: Optional[str] = None
    wrk_doc_nm: Optional[str] = None
    wrk_doc_file: Optional[str] = Field(
        None,
        description="파일 바이트의 표준 Base64 문자열. DB NULL이면 null.",
        json_schema_extra={"contentEncoding": "base64"},
    )
    wrk_doc_file_nm: Optional[str] = None
    wrk_doc_rmk: Optional[str] = None
    itm_cd: Optional[str] = None
    itm_wrk_doc_seq: Optional[int] = None
    chnl_cd: Optional[str] = None


class DwgItmSopListResponse(BaseModel):
    items: List[DwgItmSopListItem]
    count: int
