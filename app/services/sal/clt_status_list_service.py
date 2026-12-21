import re

from sqlalchemy import text
from sqlalchemy.orm import Session

from app.schemas.sal.clt_status_list_schema import CltStatusListItem


class CltStatusListService:
    """수금현황 조회. 금액, 상태 및 정렬은 DB 프로시저에서 처리한다."""

    @staticmethod
    def get_list(*, db: Session, chnl_cd: str, ym: str, co_no: str | None = None, area_cd: str | None = None, clt_st: str = "A", sl_usr_id: str | None = None) -> list[CltStatusListItem]:
        chnl_cd = chnl_cd.strip() if chnl_cd else ""
        if not chnl_cd:
            raise ValueError('로그인 채널코드를 확인할 수 없습니다.')
        if not re.fullmatch(r"[0-9]{4}-(0[1-9]|1[0-2])", ym or "") or ym.startswith("0000"):
            raise ValueError("조회년월은 YYYY-MM 형식의 유효한 월이어야 합니다.")
        if clt_st not in ("A", "N", "P", "C", "O", "Z"):
            raise ValueError('수금상태는 A/N/P/C/O/Z 중 하나여야 합니다.')
        filters = {"co_no": co_no, "area_cd": area_cd, "sl_usr_id": sl_usr_id}
        for key, value in filters.items():
            if value is not None:
                value = value.strip()
                filters[key] = None if not value or value.lower() in ("null", "none", "undefined") else value
        params = {"chnl_cd": chnl_cd, "ym": ym, "clt_st": clt_st, **filters}
        sql = text("""
            EXEC dbo.SP_SAL_CLT_STATUS_LIST
                 @CHNL_CD = :chnl_cd, @YM = :ym,
                 @CO_NO = :co_no, @AREA_CD = :area_cd, @CLT_ST = :clt_st, @SL_USR_ID = :sl_usr_id
        """)
        rows = db.execute(sql, params).mappings().all()
        return [
            CltStatusListItem(
                rn=row.get("RN"),
                slRlseNo=row.get("SL_RLSE_NO"),
                slRlseDt=row.get("SL_RLSE_DT"),
                areaCd=row.get("AREA_CD"),
                coNo=row.get("CO_NO"),
                coNm=row.get("CO_NM"),
                slUsrId=row.get("SL_USR_ID"),
                supplyAmt=row.get("SUPPLY_AMT"),
                taxAmt=row.get("TAX_AMT"),
                slAmt=row.get("SL_AMT"),
                prevRmnAmt=row.get("PREV_RMN_AMT"),
                prevSaleAmt=row.get("PREV_SALE_AMT"),
                curSaleAmt=row.get("CUR_SALE_AMT"),
                totalSaleAmt=row.get("TOTAL_SALE_AMT"),
                prevCltAmt=row.get("PREV_CLT_AMT"),
                prevDcAmt=row.get("PREV_DC_AMT"),
                curCltAmt=row.get("CUR_CLT_AMT"),
                curDcAmt=row.get("CUR_DC_AMT"),
                cltAmt=row.get("CLT_AMT"),
                cltDcAmt=row.get("CLT_DC_AMT"),
                settleAmt=row.get("SETTLE_AMT"),
                rmnAmt=row.get("RMN_AMT"),
                lastCltDt=row.get("LAST_CLT_DT"),
                cltCnt=row.get("CLT_CNT"),
                cltSt=row.get("CLT_ST"),
                cltStNm=row.get("CLT_ST_NM"),
                slRmk=row.get("SL_RMK"),
            )
            for row in rows
        ]
