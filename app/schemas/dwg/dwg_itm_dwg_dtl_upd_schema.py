from __future__ import annotations

from typing import Optional

from pydantic import BaseModel, ConfigDict, Field, field_validator


class ManItmDwgDtlUpdRequest(BaseModel):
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
                    "itm_dwg_seq": 1,
                }
            ]
        }
    )

    itm_cd: str = Field(..., description="품목코드")
    itm_dwg_seq: int = Field(..., description="도면 순번")
    dwg_nm: Optional[str] = Field(None, max_length=200, description="생략 시 유지, null 거부. 도면명")
    dwg_file: Optional[str] = Field(
        None,
        description="파일 내용의 표준 Base64 문자열. data URL 접두사 없이 패딩 포함. 생략 시 유지, null 거부, 빈 문자열은 0바이트 파일로 교체.",
        examples=["JVBERi0xLjQKJUVPRgo="],
        json_schema_extra={"contentEncoding": "base64"},
    )
    dwg_file_nm: Optional[str] = Field(None, max_length=200, description="생략 시 유지, null 거부. 도면 파일명")
    dwg_rmk: Optional[str] = Field(None, max_length=500, description="생략 시 유지, null 거부. 도면 비고")
    delt_flg: Optional[str] = Field("N", description="생략 시 유지, null 거부. 삭제 여부")

    @field_validator('dwg_nm', 'dwg_file', 'dwg_file_nm', 'dwg_rmk', 'delt_flg', mode="before")
    @classmethod
    def reject_explicit_null(cls, value):
        if value is None:
            raise ValueError("명시적 null은 지원하지 않습니다. 기존 값을 유지하려면 필드를 생략하세요.")
        return value


class ManItmDwgDtlUpdResponse(BaseModel):
    rtn_cd: str
    rtn_msg: str
    itm_cd: Optional[str] = None
    itm_dwg_seq: Optional[int] = None
