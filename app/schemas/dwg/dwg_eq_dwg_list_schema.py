from __future__ import annotations

from typing import List, Optional

from pydantic import BaseModel, Field


class DwgEqDwgListItem(BaseModel):
    rn: Optional[int] = None
    cre_dt: Optional[str] = None
    cre_usr_id: Optional[str] = None
    eq_nm: Optional[str] = None
    eq_file: Optional[str] = Field(
        None,
        description="파일 바이트의 표준 Base64 문자열. DB NULL이면 null.",
        json_schema_extra={"contentEncoding": "base64"},
    )
    eq_file_nm: Optional[str] = None
    eq_rmk: Optional[str] = None
    prod_eq_no: Optional[str] = None
    itm_eq_seq: Optional[int] = None
    chnl_cd: Optional[str] = None


class DwgEqDwgListResponse(BaseModel):
    items: List[DwgEqDwgListItem]
    count: int
