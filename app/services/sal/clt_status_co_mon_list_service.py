import re

from sqlalchemy import text
from sqlalchemy.orm import Session

from app.schemas.sal.clt_status_co_mon_list_schema import CltStatusCoMonListItem


class CltStatusCoMonListService:
    """수금현황 조회. 금액, 상태 및 정렬은 DB 프로시저에서 처리한다."""

    @staticmethod
    def get_list(*, db: Session, chnl_cd: str, ym: str, co_no: str | None = None, area_cd: str | None = None) -> list[CltStatusCoMonListItem]:
        chnl_cd = chnl_cd.strip() if chnl_cd else ""
        if not chnl_cd:
            raise ValueError('로그인 채널코드를 확인할 수 없습니다.')
        if not re.fullmatch(r"[0-9]{4}-(0[1-9]|1[0-2])", ym or "") or ym.startswith("0000"):
            raise ValueError("조회년월은 YYYY-MM 형식의 유효한 월이어야 합니다.")
        filters = {"co_no": co_no, "area_cd": area_cd}
        for key, value in filters.items():
            if value is not None:
                value = value.strip()
                filters[key] = None if not value or value.lower() in ("null", "none", "undefined") else value
        params = {"chnl_cd": chnl_cd, "ym": ym, **filters}
        sql = text("""
            EXEC dbo.SP_SAL_CLT_STATUS_CO_MON_LIST
                 @CHNL_CD = :chnl_cd, @YM = :ym,
                 @CO_NO = :co_no, @AREA_CD = :area_cd
        """)
        rows = db.execute(sql, params).mappings().all()
        return [
            CltStatusCoMonListItem(
                rn=row.get("RN"),
                coNo=row.get("CO_NO"),
                coNm=row.get("CO_NM"),
                prevRmnAmt=row.get("PREV_RMN_AMT"),
                curSaleAmt=row.get("CUR_SALE_AMT"),
                curCltAmt=row.get("CUR_CLT_AMT"),
                curDcAmt=row.get("CUR_DC_AMT"),
                rmnAmt=row.get("RMN_AMT"),
            )
            for row in rows
        ]
