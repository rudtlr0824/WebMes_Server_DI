from datetime import date

from sqlalchemy import text
from sqlalchemy.orm import Session

from app.schemas.sal.trd_stmt_schema import TrdStmtItem


class TrdStmtService:
    """거래명세서 목록 조회. 금액 계산은 DB 프로시저에서 수행한다."""

    @staticmethod
    def get_list(
        *,
        db: Session,
        chnl_cd: str,
        fm_dt: date,
        to_dt: date,
        co_no: str | None = None,
    ) -> list[TrdStmtItem]:
        chnl_cd = chnl_cd.strip() if chnl_cd else ""
        if co_no is not None:
            co_no = co_no.strip()
            if co_no == "" or co_no.lower() in ("null", "none", "undefined"):
                co_no = None

        if not chnl_cd:
            raise ValueError("로그인 채널코드를 확인할 수 없습니다.")
        if fm_dt is None or to_dt is None:
            raise ValueError("조회 시작일과 종료일은 필수입니다.")
        if fm_dt > to_dt:
            raise ValueError("조회 시작일은 종료일보다 클 수 없습니다.")
        if to_dt == date.max:
            raise ValueError("조회 종료일은 9999-12-31보다 이전이어야 합니다.")

        sql = text("""
            EXEC dbo.SP_SAL_TRD_STMT_LIST
                 @CHNL_CD = :chnl_cd,
                 @FM_DT   = :fm_dt,
                 @TO_DT   = :to_dt,
                 @CO_NO   = :co_no
        """)
        result = db.execute(
            sql,
            {
                "chnl_cd": chnl_cd,
                "fm_dt": fm_dt.isoformat(),
                "to_dt": to_dt.isoformat(),
                "co_no": co_no,
            },
        )
        rows = result.mappings().all()

        return [
            TrdStmtItem(
                rn=row.get("RN"),
                insrlNo=row.get("INSRL_NO"),
                insrlSeq=row.get("INSRL_SEQ"),
                slRlseNo=row.get("SL_RLSE_NO"),
                slRlseDt=row.get("SL_RLSE_DT"),
                inaudDt=row.get("INAUD_DT"),
                coNo=row.get("CO_NO"),
                coNm=row.get("CO_NM"),
                itmCd=row.get("ITM_CD"),
                itmNm=row.get("ITM_NM"),
                slItmQty=row.get("SL_ITM_QTY"),
                inaudQty=row.get("INAUD_QTY"),
                itmPrc=row.get("ITM_PRC"),
                supplyAmt=row.get("SUPPLY_AMT"),
                taxAmt=row.get("TAX_AMT"),
                totalAmt=row.get("TOTAL_AMT"),
                inaudRmk=row.get("INAUD_RMK"),
            )
            for row in rows
        ]
