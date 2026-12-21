from __future__ import annotations

from typing import Optional

from pydantic import BaseModel, ConfigDict, Field, field_validator


class DwgEqDwgUpdRequest(BaseModel):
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
                    "itm_eq_seq": 1,
                }
            ]
        }
    )

    prod_eq_no: str = Field(..., description="설비번호")
    itm_eq_seq: int = Field(..., description="설비도면 이력 순번")
    eq_nm: Optional[str] = Field(None, max_length=200, description="생략 시 유지, null 거부. 설비도면명")
    eq_file: Optional[str] = Field(
        None,
        description="파일 내용의 표준 Base64 문자열. data URL 접두사 없이 패딩 포함. 생략 시 유지, null 거부, 빈 문자열은 0바이트 파일로 교체.",
        examples=["JVBERi0xLjQKJUVPRgo="],
        json_schema_extra={"contentEncoding": "base64"},
    )
    eq_rmk: Optional[str] = Field(None, max_length=500, description="생략 시 유지, null 거부. 설비도면 비고")
    eq_file_nm: Optional[str] = Field(None, max_length=200, description="생략 시 유지, null 거부. 설비도면 파일명")
    delt_flg: Optional[str] = Field("N", description="생략 시 유지, null 거부. 삭제 여부")

    @field_validator('eq_nm', 'eq_file', 'eq_file_nm', 'eq_rmk', 'delt_flg', mode="before")
    @classmethod
    def reject_explicit_null(cls, value):
        if value is None:
            raise ValueError("명시적 null은 지원하지 않습니다. 기존 값을 유지하려면 필드를 생략하세요.")
        return value


class DwgEqDwgUpdResponse(BaseModel):
    rtn_cd: str
    rtn_msg: str
    prod_eq_no: Optional[str] = None
    itm_eq_seq: Optional[int] = None
