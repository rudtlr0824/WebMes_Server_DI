from __future__ import annotations

from typing import Optional

from pydantic import BaseModel, ConfigDict, Field


class DwgEqDwgInsRequest(BaseModel):
    model_config = ConfigDict(
        json_schema_extra={
            "examples": [
                {
                    "prod_eq_no": 'EXAMPLE',
                    "eq_nm": '도면 예시',
                    "eq_file_nm": 'sample.pdf',
                    "eq_file": 'JVBERi0xLjQKJUVPRgo=',
                    "eq_rmk": 'Base64 파일',
                    "delt_flg": 'N',
                }
            ]
        }
    )

    prod_eq_no: str = Field(..., description="설비번호")
    eq_nm: Optional[str] = Field(None, max_length=200, description="설비도면명")
    eq_file_nm: Optional[str] = Field(None, max_length=200, description="설비도면 파일명")
    eq_rmk: Optional[str] = Field(None, max_length=500, description="설비도면 비고")
    eq_file: Optional[str] = Field(
        None,
        description="파일 내용의 표준 Base64 문자열. data URL 접두사 없이 패딩 포함.",
        examples=["JVBERi0xLjQKJUVPRgo="],
        json_schema_extra={"contentEncoding": "base64"},
    )
    delt_flg: Optional[str] = Field("N", description="삭제 여부")


class DwgEqDwgInsResponse(BaseModel):
    rtn_cd: str
    rtn_msg: str
    prod_eq_no: Optional[str] = None
    itm_eq_seq: Optional[int] = None
