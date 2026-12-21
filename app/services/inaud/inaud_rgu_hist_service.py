from datetime import date

from sqlalchemy import text
from sqlalchemy.orm import Session

from app.schemas.inaud.inaud_rgu_hist_schema import (
    InaudRguHistItem,
    InaudRguHistResponse,
)


class InaudRguHistService:
    """
    발주 정입고 등록내역 조회 서비스
    """

    @staticmethod
    def get_list(
        *,
        db: Session,
        chnl_cd: str,
        fm_dt: date,
        to_dt: date,
    ) -> InaudRguHistResponse:
        """
        조회기간을 기준으로 발주 정입고 완료 등록내역을 조회한다.
        """

        chnl_cd = chnl_cd.strip() if chnl_cd else ""

        if not chnl_cd:
            raise ValueError("로그인 채널코드를 확인할 수 없습니다.")

        if fm_dt is None:
            raise ValueError("조회 시작일은 필수입니다.")

        if to_dt is None:
            raise ValueError("조회 종료일은 필수입니다.")

        if fm_dt > to_dt:
            raise ValueError("조회 시작일은 종료일보다 클 수 없습니다.")

        sql = text("""
            EXEC dbo.SP_INAUD_RGU_HIST
                 @CHNL_CD = :chnl_cd,
                 @FM_DT   = :fm_dt,
                 @TO_DT   = :to_dt
        """)

        result = db.execute(
            sql,
            {
                "chnl_cd": chnl_cd,
                "fm_dt": fm_dt.isoformat(),
                "to_dt": to_dt.isoformat(),
            },
        )

        rows = result.mappings().all()

        data = [
            InaudRguHistItem(
                rn=row.get("RN"),
                creDt=row.get("CRE_DT"),
                insrlNm=row.get("INSRL_NM"),
                coNm=row.get("CO_NM"),
                itmCd=row.get("ITM_CD"),
                itmNm=row.get("ITM_NM"),
                itmSzNm=row.get("ITM_SZ_NM"),
                purQty=row.get("PUR_QTY"),
                itmQty=row.get("ITM_QTY"),
                inaudQty=row.get("INAUD_QTY"),
                purRmnQty=row.get("PUR_RMN_QTY"),
                uomNm=row.get("UOM_NM"),
                inaudPrc=row.get("INAUD_PRC"),
                inaudAmt=row.get("INAUD_AMT"),
                purOrdNm=row.get("PUR_ORD_NM"),
                inaudRmk=row.get("INAUD_RMK"),
                itmGrpClssCd=row.get("ITM_GRP_CLSS_CD"),
                n1stItmGrpCd=row.get("N1ST_ITM_GRP_CD"),
                n1stItmGrpNm=row.get("N1ST_ITM_GRP_NM"),
                mtrlNmNm=row.get("MTRL_NM_NM"),
                ordNo=row.get("ORD_NO"),
                ordSeq=row.get("ORD_SEQ"),
                insrlNo=row.get("INSRL_NO"),
                insrlSeq=row.get("INSRL_SEQ"),
                coNo=row.get("CO_NO"),
            )
            for row in rows
        ]

        return InaudRguHistResponse(
            rtnCd="OK",
            rtnMsg="조회 완료",
            data=data,
        )
