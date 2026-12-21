import re

from sqlalchemy import text
from sqlalchemy.orm import Session

from app.schemas.sal.clt_status_sum_schema import CltStatusSumResponse


class CltStatusSumService:
    """수금현황 조회. 월별 채권 집계는 DB 프로시저에서 처리한다."""

    @staticmethod
    def get_summary(*, db: Session, chnl_cd: str, ym: str, co_no: str | None = None, area_cd: str | None = None) -> CltStatusSumResponse:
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
            EXEC dbo.SP_SAL_CLT_STATUS_SUM
                 @CHNL_CD = :chnl_cd, @YM = :ym,
                 @CO_NO = :co_no, @AREA_CD = :area_cd
        """)
        rows = db.execute(sql, params).mappings().all()
        if not rows:
            raise RuntimeError("수금현황 요약 프로시저가 필수 집계 행을 반환하지 않았습니다.")
        row = rows[0]
        return CltStatusSumResponse(
            totalPrevRmnAmt=row.get("TOTAL_PREV_RMN_AMT"),
            totalSaleAmt=row.get("TOTAL_SALE_AMT"),
            totalCltAmt=row.get("TOTAL_CLT_AMT"),
            totalDcAmt=row.get("TOTAL_DC_AMT"),
            totalRmnAmt=row.get("TOTAL_RMN_AMT"),
            coCnt=row.get("CO_CNT"),
        )
