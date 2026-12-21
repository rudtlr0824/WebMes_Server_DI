from datetime import date

from sqlalchemy import text
from sqlalchemy.orm import Session

from app.schemas.inaud.inaud_rgu_dtl_list_schema import (
    InaudRguDtlListItem,
    InaudRguDtlListResponse,
)


class InaudRguDtlListService:
    """
    발주 정입고 품목 상세 조회 서비스
    """

    @staticmethod
    def get_list(
        *,
        db: Session,
        chnl_cd: str,
        fm_dt: date,
        to_dt: date,
        co_cd: str | None = None,
    ) -> InaudRguDtlListResponse:
        """
        조회기간과 거래처를 기준으로 정입고 가능한 가입고 품목을 조회한다.
        """

        chnl_cd = chnl_cd.strip() if chnl_cd else ""

        if co_cd is not None:
            co_cd = co_cd.strip()

            if co_cd == "" or co_cd.lower() in ("null", "none", "undefined"):
                co_cd = None

        if not chnl_cd:
            raise ValueError("로그인 채널코드를 확인할 수 없습니다.")

        if fm_dt is None:
            raise ValueError("조회 시작일은 필수입니다.")

        if to_dt is None:
            raise ValueError("조회 종료일은 필수입니다.")

        if fm_dt > to_dt:
            raise ValueError("조회 시작일은 종료일보다 클 수 없습니다.")

        sql = text("""
            EXEC dbo.SP_INAUD_RGU_DTL_LIST
                 @CHNL_CD = :chnl_cd,
                 @FM_DT   = :fm_dt,
                 @TO_DT   = :to_dt,
                 @CO_CD   = :co_cd
        """)

        result = db.execute(
            sql,
            {
                "chnl_cd": chnl_cd,
                "fm_dt": fm_dt.isoformat(),
                "to_dt": to_dt.isoformat(),
                "co_cd": co_cd,
            },
        )

        rows = result.mappings().all()

        data = [
            InaudRguDtlListItem(
                rn=row.get("RN"),
                purDt=row.get("PUR_DT"),
                purOrdNm=row.get("PUR_ORD_NM"),
                itmCd=row.get("ITM_CD"),
                itmNm=row.get("ITM_NM"),
                itmSzNm=row.get("ITM_SZ_NM"),
                itmQty=row.get("ITM_QTY"),
                purRmnQty=row.get("PUR_RMN_QTY"),
                purInQty=row.get("PUR_IN_QTY"),
                uomNm=row.get("UOM_NM"),
                coUtPrc=row.get("CO_UT_PRC"),
                purAmt=row.get("PUR_AMT"),
                inaudTmpNm=row.get("INAUD_TMP_NM"),
                itmRmk=row.get("ITM_RMK"),
                n1stItmGrpNm=row.get("N1ST_ITM_GRP_NM"),
                mtrlNmNm=row.get("MTRL_NM_NM"),
                inaudTmpNo=row.get("INAUD_TMP_NO"),
                inaudTmpSeq=row.get("INAUD_TMP_SEQ"),
                purOrdNo=row.get("PUR_ORD_NO"),
                purOrdSeq=row.get("PUR_ORD_SEQ"),
            )
            for row in rows
        ]

        return InaudRguDtlListResponse(
            rtnCd="OK",
            rtnMsg="조회 완료",
            data=data,
        )
