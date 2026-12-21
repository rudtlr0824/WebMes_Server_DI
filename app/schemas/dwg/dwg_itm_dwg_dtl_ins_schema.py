from __future__ import annotations

from typing import Optional

from pydantic import BaseModel, ConfigDict, Field


class ManItmDwgDtlInsRequest(BaseModel):
    model_config = ConfigDict(
        json_schema_extra={
            "examples": [
                {
                    "itm_cd": 'EXAMPLE',
                    "dwg_nm": '도면 예시',
                    "dwg_file_nm": 'sample.pdf',
                    "dwg_file": 'JVBERi0xLjQKJUVPRgo=',
                    "dwg_rmk": 'Base64 파일',
                    "delt_flg": 'N',
                }
            ]
        }
    )

    itm_cd: str = Field(..., description="품목코드")
    dwg_nm: str = Field(..., max_length=200, description="도면명")
    dwg_file: Optional[str] = Field(
        None,
        description="파일 내용의 표준 Base64 문자열. data URL 접두사 없이 패딩 포함.",
        examples=["JVBERi0xLjQKJUVPRgo="],
        json_schema_extra={"contentEncoding": "base64"},
    )
    dwg_file_nm: Optional[str] = Field(None, max_length=200, description="도면 파일명")
    dwg_rmk: Optional[str] = Field(None, max_length=500, description="비고")
    delt_flg: Optional[str] = Field("N", description="삭제여부")


class ManItmDwgDtlInsResponse(BaseModel):
    rtn_cd: str
    rtn_msg: str
    itm_cd: Optional[str] = None
    itm_dwg_seq: Optional[int] = None
