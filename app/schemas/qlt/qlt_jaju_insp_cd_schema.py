from pydantic import BaseModel
from typing import List, Optional
from decimal import Decimal


class QltJajuInspCdRequest(BaseModel):
    itmCd: str
    inspTpCd: str


class QltJajuInspCdItem(BaseModel):
    rn: Optional[int] = None
    itmCd: Optional[str] = None  # 재공품번
    itmNm: Optional[str] = None
    inspSeq: Optional[Decimal] = None  # 순번

    inspN1stClssNm: Optional[str] = None  # 측정항목명
    inspN2ndClssNm: Optional[str] = None  # 규격설명
    inspN3rdClssNm: Optional[str] = None  # 규격설명 2

    inspTpCd: Optional[str] = None  # 판정값 타입
    inspTpNm: Optional[str] = None

    inspChrTrueVal: Optional[str] = None  # 기준범위(정성적내용)
    inspNoTolVal: Optional[Decimal] = None  # 기준치(정량적내용)
    inspMaxVal: Optional[Decimal] = None  # 상한(정량적내용)
    inspMinVal: Optional[Decimal] = None  # 하한 (정량적내용)

    chnlCd: Optional[str] = None
    inspOrdSeq: Optional[int] = None  # 정렬순번
    custItmCd: Optional[str] = None  # 품번
    creUsrId: Optional[str] = None
    updUsrId: Optional[str] = None


class QltJajuInspCdResponse(BaseModel):
    rtnCd: str
    rtnMsg: str
    data: List[QltJajuInspCdItem]