from pydantic import BaseModel
from typing import List, Optional
from datetime import date
from decimal import Decimal


class QltJajuDtlRequest(BaseModel):
    itmCd: str
    inspSelfClssCd: str
    inspSelfDt: date
    inspTpCd: str


class QltJajuDtlItem(BaseModel):
    itmCd: Optional[str] = None
    itmNm: Optional[str] = None
    itmGrpNm: Optional[str] = None
    itmSzNm: Optional[str] = None
    inspItmImg: Optional[str] = None

    inspN1stClssNm: Optional[str] = None
    inspN2ndClssNm: Optional[str] = None
    inspN3rdClssNm: Optional[str] = None
    inspN4thClssNm: Optional[str] = None

    inspTpCd: Optional[str] = None
    inspTpNm: Optional[str] = None
    inspNoSgnCd: Optional[str] = None
    inspChrTrueVal: Optional[str] = None

    inspNoTolVal: Optional[Decimal] = None
    inspMaxVal: Optional[Decimal] = None
    inspMinVal: Optional[Decimal] = None

    inspSelfVal: Optional[Decimal] = None
    inspSelfVal2: Optional[Decimal] = None
    inspSelfVal3: Optional[Decimal] = None
    inspSelfVal4: Optional[Decimal] = None
    inspSelfVal5: Optional[Decimal] = None

    okFlg: Optional[str] = None
    okFlg2: Optional[str] = None
    okFlg3: Optional[str] = None
    okFlg4: Optional[str] = None
    okFlg5: Optional[str] = None

    cfmFlg: Optional[str] = None
    cfmFlg2: Optional[str] = None
    cfmFlg3: Optional[str] = None
    cfmFlg4: Optional[str] = None
    cfmFlg5: Optional[str] = None

    inspSeq: Optional[Decimal] = None
    custItmCd: Optional[str] = None
    inspOrdSeq: Optional[int] = None

    itmPlsteFile: Optional[str] = None
    itmStdFile: Optional[str] = None
    inspSelfDt: Optional[str] = None
    inspHisFlg: Optional[str] = None


class QltJajuDtlResponse(BaseModel):
    rtnCd: str
    rtnMsg: str
    data: List[QltJajuDtlItem]
