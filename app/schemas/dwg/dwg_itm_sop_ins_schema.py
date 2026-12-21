from __future__ import annotations

from typing import Optional

from pydantic import BaseModel, ConfigDict, Field


class DwgItmSopInsRequest(BaseModel):
    model_config = ConfigDict(
        json_schema_extra={
            "examples": [
                {
                    "itm_cd": 'EXAMPLE',
                    "wrk_doc_nm": '도면 예시',
                    "wrk_doc_file_nm": 'sample.pdf',
                    "wrk_doc_file": 'JVBERi0xLjQKJUVPRgo=',
                    "wrk_doc_rmk": 'Base64 파일',
                    "delt_flg": 'N',
                }
            ]
        }
    )

    itm_cd: str = Field(..., description="품목코드")
    wrk_doc_nm: Optional[str] = Field(None, max_length=200, description="작업표준서명")
    wrk_doc_file: Optional[str] = Field(
        None,
        description="파일 내용의 표준 Base64 문자열. data URL 접두사 없이 패딩 포함.",
        examples=["JVBERi0xLjQKJUVPRgo="],
        json_schema_extra={"contentEncoding": "base64"},
    )
    wrk_doc_file_nm: Optional[str] = Field(None, max_length=200, description="작업표준서 파일명")
    wrk_doc_rmk: Optional[str] = Field(None, max_length=500, description="비고")
    delt_flg: Optional[str] = Field("N", description="삭제여부")


class DwgItmSopInsResponse(BaseModel):
    rtn_cd: str
    rtn_msg: str
    itm_cd: Optional[str] = None
    itm_wrk_doc_seq: Optional[int] = None
