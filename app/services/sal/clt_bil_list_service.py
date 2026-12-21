from decimal import Decimal
from datetime import date

from sqlalchemy import text
from sqlalchemy.orm import Session

from app.schemas.sal.clt_bil_list_schema import CltBilListItem


class CltBilListService:
    """수금일자 기준 수금 내역 조회. 검색 및 집계는 DB 프로시저에서 수행한다."""

    @staticmethod
    def get_list(
        *,
        db: Session,
        chnl_cd: str,
        fm_dt: date,
        to_dt: date,
        co_no: str | None = None,
        clt_bil_no: str | None = None,
        area_cd: str | None = None,
    ) -> list[CltBilListItem]:
        chnl_cd = chnl_cd.strip() if chnl_cd else ""
        conditions = []
        for value in (co_no, clt_bil_no, area_cd):
            value = value.strip() if value is not None else None
            if value == "" or (value is not None and value.lower() in ("null", "none", "undefined")):
                value = None
            conditions.append(value)
        co_no, clt_bil_no, area_cd = conditions

        if not chnl_cd:
            raise ValueError("로그인 채널코드를 확인할 수 없습니다.")
        if fm_dt is None or to_dt is None:
            raise ValueError("조회 시작일과 종료일은 필수입니다.")
        if fm_dt > to_dt:
            raise ValueError("조회 시작일은 종료일보다 클 수 없습니다.")
        if to_dt == date.max:
            raise ValueError("조회 종료일은 9999-12-31보다 이전이어야 합니다.")

        sql = text("""
            EXEC dbo.SP_SAL_CLT_BIL_LIST
                 @CHNL_CD = :chnl_cd,
                 @FM_DT   = :fm_dt,
                 @TO_DT   = :to_dt,
                 @CO_NO   = :co_no,
                 @CLT_BIL_NO = :clt_bil_no,
                 @AREA_CD = :area_cd
        """)
        result = db.execute(
            sql,
            {
                "chnl_cd": chnl_cd,
                "fm_dt": fm_dt.isoformat(),
                "to_dt": to_dt.isoformat(),
                "co_no": co_no,
                "clt_bil_no": clt_bil_no,
                "area_cd": area_cd,
            },
        )
        rows = result.mappings().all()

        return [
            CltBilListItem(
                rn=row.get("RN"),
                cltBilCd=row.get("CLT_BIL_CD"),
                cltDcRt=row.get("CLT_DC_RT"),
                cltDcAmt=row.get("CLT_DC_AMT") if row.get("CLT_DC_AMT") is not None else Decimal("0"),
                lossFlg=row.get("LOSS_FLG"),
                settleAmt=row.get("SETTLE_AMT"),
                dtlDcAmt=row.get("DTL_DC_AMT") if row.get("DTL_DC_AMT") is not None else Decimal("0"),
                cltBilNo=row.get("CLT_BIL_NO"),
                cltBilDt=row.get("CLT_BIL_DT"),
                areaCd=row.get("AREA_CD"),
                coNo=row.get("CO_NO"),
                coNm=row.get("CO_NM"),
                cltCd=row.get("CLT_CD"),
                bankAcctCd=row.get("BANK_ACCT_CD"),
                bankAcctNm=row.get("BANK_ACCT_NM"),
                cltUsrNm=row.get("CLT_USR_NM"),
                cltAmt=row.get("CLT_AMT"),
                dtlCnt=row.get("DTL_CNT"),
                dtlCltAmt=row.get("DTL_CLT_AMT"),
                bilRmk=row.get("BIL_RMK"),
                creUsrId=row.get("CRE_USR_ID"),
                creDt=row.get("CRE_DT"),
                updUsrId=row.get("UPD_USR_ID"),
                updDt=row.get("UPD_DT"),
            )
            for row in rows
        ]
