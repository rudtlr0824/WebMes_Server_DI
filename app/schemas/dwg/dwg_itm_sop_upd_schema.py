from __future__ import annotations

from typing import Optional

from pydantic import BaseModel, ConfigDict, Field, field_validator


class DwgItmSopUpdRequest(BaseModel):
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
                    "itm_wrk_doc_seq": 1,
                }
            ]
        }
    )

    itm_cd: str = Field(..., description="품목코드")
    itm_wrk_doc_seq: int = Field(..., description="작업표준서 순번")
    wrk_doc_nm: Optional[str] = Field(None, max_length=200, description="생략 시 유지, null 거부. 작업표준서명")
    wrk_doc_file: Optional[str] = Field(
        None,
        description="파일 내용의 표준 Base64 문자열. data URL 접두사 없이 패딩 포함. 생략 시 유지, null 거부, 빈 문자열은 0바이트 파일로 교체.",
        examples=["JVBERi0xLjQKJUVPRgo="],
        json_schema_extra={"contentEncoding": "base64"},
    )
    wrk_doc_file_nm: Optional[str] = Field(None, max_length=200, description="생략 시 유지, null 거부. 작업표준서 파일명")
    wrk_doc_rmk: Optional[str] = Field(None, max_length=500, description="생략 시 유지, null 거부. 작업표준서 비고")
    delt_flg: Optional[str] = Field("N", description="생략 시 유지, null 거부. 삭제 여부")

    @field_validator('wrk_doc_nm', 'wrk_doc_file', 'wrk_doc_file_nm', 'wrk_doc_rmk', 'delt_flg', mode="before")
    @classmethod
    def reject_explicit_null(cls, value):
        if value is None:
            raise ValueError("명시적 null은 지원하지 않습니다. 기존 값을 유지하려면 필드를 생략하세요.")
        return value


class DwgItmSopUpdResponse(BaseModel):
    rtn_cd: str
    rtn_msg: str
    itm_cd: Optional[str] = None
    itm_wrk_doc_seq: Optional[int] = None
