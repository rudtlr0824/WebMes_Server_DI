from __future__ import annotations

from typing import Optional

from pydantic import BaseModel, ConfigDict, Field


class DwgMoldDwgInsRequest(BaseModel):
    model_config = ConfigDict(
        json_schema_extra={
            "examples": [
                {
                    "mold_no": 'EXAMPLE',
                    "mold_nm": '도면 예시',
                    "mold_file_nm": 'sample.pdf',
                    "mold_file": 'JVBERi0xLjQKJUVPRgo=',
                    "mold_rmk": 'Base64 파일',
                    "delt_flg": 'N',
                }
            ]
        }
    )

    mold_no: str = Field(..., description="금형코드")
    mold_nm: str = Field(..., max_length=200, description="금형도면명")
    mold_file: Optional[str] = Field(
        None,
        description="파일 내용의 표준 Base64 문자열. data URL 접두사 없이 패딩 포함.",
        examples=["JVBERi0xLjQKJUVPRgo="],
        json_schema_extra={"contentEncoding": "base64"},
    )
    mold_file_nm: str = Field(..., min_length=1, max_length=200, description="금형도면 파일명(DB NOT NULL, 필수)")
    mold_rmk: str = Field(..., max_length=500, description="금형도면 비고")
    delt_flg: str = Field("N", description="삭제 여부")


class DwgMoldDwgInsResponse(BaseModel):
    rtn_cd: str
    rtn_msg: str
    mold_cd: Optional[str] = None
    itm_mold_seq: Optional[int] = None
