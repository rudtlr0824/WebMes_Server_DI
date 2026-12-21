from __future__ import annotations

from typing import Optional

from pydantic import BaseModel, ConfigDict, Field, field_validator


class DwgMoldDwgUpdRequest(BaseModel):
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
                    "itm_mold_seq": 1,
                }
            ]
        }
    )

    mold_no: str = Field(..., description="금형코드")
    itm_mold_seq: int = Field(..., description="금형도면 이력 순번")
    mold_nm: Optional[str] = Field(None, max_length=200, description="생략 시 유지, null 거부. 금형도면명")
    mold_file: Optional[str] = Field(
        None,
        description="파일 내용의 표준 Base64 문자열. data URL 접두사 없이 패딩 포함. 생략 시 유지, null 거부, 빈 문자열은 0바이트 파일로 교체.",
        examples=["JVBERi0xLjQKJUVPRgo="],
        json_schema_extra={"contentEncoding": "base64"},
    )
    mold_file_nm: Optional[str] = Field(None, min_length=1, max_length=200, description="금형도면 파일명. 생략 시 유지, null 거부")
    mold_rmk: Optional[str] = Field(None, max_length=500, description="생략 시 유지, null 거부. 금형도면 비고")
    delt_flg: Optional[str] = Field("N", description="생략 시 유지, null 거부. 삭제 여부")

    @field_validator('mold_nm', 'mold_file', 'mold_file_nm', 'mold_rmk', 'delt_flg', mode="before")
    @classmethod
    def reject_explicit_null(cls, value):
        if value is None:
            raise ValueError("명시적 null은 지원하지 않습니다. 기존 값을 유지하려면 필드를 생략하세요.")
        return value


class DwgMoldDwgUpdResponse(BaseModel):
    rtn_cd: str
    rtn_msg: str
    mold_cd: Optional[str] = None
    itm_mold_seq: Optional[int] = None
