from datetime import date

from sqlalchemy import text
from sqlalchemy.orm import Session

from app.schemas.inaud.inaud_igs_hist_schema import (
    InaudIgsHistItem,
    InaudIgsHistResponse,
)


class InaudIgsHistService:
    """
    판매등록 이력 조회 서비스
    """

    @staticmethod
    def get_list(
        *,
        db: Session,
        chnl_cd: str,
        fm_dt: date,
        to_dt: date,
        co_no: str | None = None,
    ) -> InaudIgsHistResponse:
        """
        조회기간 및 거래처를 기준으로 판매등록 완료 이력을 조회한다.
        """

        chnl_cd = chnl_cd.strip() if chnl_cd else ""

        if co_no is not None:
            co_no = co_no.strip()

            if co_no == "" or co_no.lower() in ("null", "none", "undefined"):
                co_no = None

        if not chnl_cd:
            raise ValueError("로그인 채널코드를 확인할 수 없습니다.")

        if fm_dt is None:
            raise ValueError("조회 시작일은 필수입니다.")

        if to_dt is None:
            raise ValueError("조회 종료일은 필수입니다.")

        if fm_dt > to_dt:
            raise ValueError("조회 시작일은 종료일보다 클 수 없습니다.")

        sql = text("""
            EXEC dbo.SP_INAUD_IGS_HIST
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

        data = [
            InaudIgsHistItem(
                rn=row.get("RN"),
                insrlNo=row.get("INSRL_NO"),
                insrlSeq=row.get("INSRL_SEQ"),
                coNm=row.get("CO_NM"),
                slRlseNo=row.get("SL_RLSE_NO"),
                slRlseDt=row.get("SL_RLSE_DT"),
                creDt=row.get("CRE_DT"),
                itmCd=row.get("ITM_CD"),
                itmNm=row.get("ITM_NM"),
                itmSzNm=row.get("ITM_SZ_NM"),
                uomNm=row.get("UOM_NM"),
                slItmQty=row.get("SL_ITM_QTY"),
                itmQty=row.get("ITM_QTY"),
                rmnQty=row.get("RMN_QTY"),
                slItmPrcVal=row.get("SL_ITM_PRC_VAL"),
                itmPrc=row.get("ITM_PRC"),
                slRtnItmTaxAmt=row.get("SL_RTN_ITM_TAX_AMT"),
                itmAmt=row.get("ITM_AMT"),
                slOrdNm=row.get("SL_ORD_NM"),
                slItmRmk=row.get("SL_ITM_RMK"),
                dueFxDt=row.get("DUE_FX_DT"),
                knt=row.get("KNT"),
                coNo=row.get("CO_NO"),
                slItmPrcDcRt=row.get("SL_ITM_PRC_DC_RT"),
                slOrdNo=row.get("SL_ORD_NO"),
                slOrdSeq=row.get("SL_ORD_SEQ"),
                lotNo=row.get("LOT_NO"),
                slN1stNm=row.get("SL_N1ST_NM"),
                slN2ndNm=row.get("SL_N2ND_NM"),
            )
            for row in rows
        ]

        return InaudIgsHistResponse(
            rtnCd="OK",
            rtnMsg="조회 완료",
            data=data,
        )
