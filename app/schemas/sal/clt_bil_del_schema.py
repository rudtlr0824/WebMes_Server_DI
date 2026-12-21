from decimal import Decimal

from pydantic import BaseModel, Field, field_validator


class CltBilDelReq(BaseModel):
    areaCd: str = Field(..., min_length=1, max_length=20, description="삭제할 수금의 영업지역코드")
    cltBilNo: str = Field(..., min_length=1, max_length=20, description="삭제할 수금번호")

    model_config = {
        "extra": "forbid",
        "json_schema_extra": {"example": {"areaCd": "100", "cltBilNo": "AP261019-0001"}},
    }

    @field_validator("areaCd", "cltBilNo")
    @classmethod
    def validate_required_code(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("영업지역코드와 수금번호는 공백일 수 없습니다.")
        return value


class CltBilDelRes(BaseModel):
    rtnCd: str = Field(..., description="처리 결과")
    chnlCd: str = Field(..., description="채널코드")
    areaCd: str = Field(..., description="영업지역코드")
    cltBilNo: str = Field(..., min_length=1, description="삭제된 수금번호")
    cltCoCd: str = Field(..., description="거래처코드")
    cltAmt: Decimal = Field(..., description="삭제 전 수금 마스터 금액")
    mstDelCnt: int = Field(..., description="삭제한 마스터 건수")
    dtlDelCnt: int = Field(..., description="삭제한 디테일 건수")
    delUsrId: str = Field(..., description="삭제 요청 사용자 ID")

    model_config = {"json_schema_extra": {"example": {
        "rtnCd": "OK", "chnlCd": "C250915-SY", "areaCd": "100",
        "cltBilNo": "AP261019-0001", "cltCoCd": "PRS-C001", "cltAmt": "3000000",
        "mstDelCnt": 1, "dtlDelCnt": 2, "delUsrId": "SY",
    }}}
