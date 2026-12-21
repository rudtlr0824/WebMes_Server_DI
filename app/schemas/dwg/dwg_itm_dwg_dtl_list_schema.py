from __future__ import annotations

from typing import List, Optional
from pydantic import BaseModel, Field


class ManItmDwgDtlListItem(BaseModel):
    rn: Optional[int] = None
    cre_dt: Optional[str] = None
    cre_usr_id: Optional[str] = None
    dwg_nm: Optional[str] = None
    dwg_file: Optional[str] = Field(
        None,
        description="파일 바이트의 표준 Base64 문자열. DB NULL이면 null.",
        json_schema_extra={"contentEncoding": "base64"},
    )
    dwg_file_nm: Optional[str] = None
    dwg_rmk: Optional[str] = None
    itm_cd: Optional[str] = None
    itm_dwg_seq: Optional[int] = None
    chnl_cd: Optional[str] = None


class ManItmDwgDtlListResponse(BaseModel):
    items: List[ManItmDwgDtlListItem]
    count: int
