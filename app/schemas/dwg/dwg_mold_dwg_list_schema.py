from __future__ import annotations

from typing import List, Optional

from pydantic import BaseModel, Field


class DwgMoldDwgListItem(BaseModel):
    rn: Optional[int] = None
    cre_dt: Optional[str] = None
    cre_usr_id: Optional[str] = None
    mold_cd: Optional[str] = None
    itm_mold_seq: Optional[int] = None
    mold_nm: Optional[str] = None
    mold_file: Optional[str] = Field(
        None,
        description="파일 바이트의 표준 Base64 문자열. DB NULL이면 null.",
        json_schema_extra={"contentEncoding": "base64"},
    )
    mold_file_nm: Optional[str] = None
    mold_rmk: Optional[str] = None
    chnl_cd: Optional[str] = None


class DwgMoldDwgListResponse(BaseModel):
    items: List[DwgMoldDwgListItem]
    count: int
