from datetime import date

from sqlalchemy import text
from sqlalchemy.orm import Session

from app.schemas.inaud.inaud_out_hist_schema import (
    InaudOutHistItem,
    InaudOutHistResponse,
)


class InaudOutHistService:
    """
    출고현황 조회 서비스
    """

    @staticmethod
    def _empty_to_none(value: str | None) -> str | None:
        """
        빈 문자열과 문자열 형태의 null을 None으로 변환한다.
        """

        if value is None:
            return None

        value = value.strip()

        if value == "" or value.lower() in ("null", "none", "undefined"):
            return None

        return value

    @staticmethod
    def get_list(
        *,
        db: Session,
        chnl_cd: str,
        fm_dt: date,
        to_dt: date,
        co_cd: str | None = None,
        inaud_cd: str | None = None,
    ) -> InaudOutHistResponse:
        """
        조회기간, 거래처 및 수불유형을 기준으로 출고현황을 조회한다.
        """

        chnl_cd = chnl_cd.strip() if chnl_cd else ""
        co_cd = InaudOutHistService._empty_to_none(co_cd)
        inaud_cd = InaudOutHistService._empty_to_none(inaud_cd)

        if not chnl_cd:
            raise ValueError("로그인 채널코드를 확인할 수 없습니다.")

        if fm_dt is None:
            raise ValueError("조회 시작일은 필수입니다.")

        if to_dt is None:
            raise ValueError("조회 종료일은 필수입니다.")

        if fm_dt > to_dt:
            raise ValueError("조회 시작일은 종료일보다 클 수 없습니다.")

        sql = text("""
            EXEC dbo.SP_INAUD_OUT_HIST
                 @CHNL_CD  = :chnl_cd,
                 @FM_DT    = :fm_dt,
                 @TO_DT    = :to_dt,
                 @CO_CD    = :co_cd,
                 @INAUD_CD = :inaud_cd
        """)

        result = db.execute(
            sql,
            {
                "chnl_cd": chnl_cd,
                "fm_dt": fm_dt.isoformat(),
                "to_dt": to_dt.isoformat(),
                "co_cd": co_cd,
                "inaud_cd": inaud_cd,
            },
        )

        rows = result.mappings().all()

        data = [
            InaudOutHistItem(
                rn=row.get("RN"),
                coNm=row.get("CO_NM"),
                prodLocNm=row.get("PROD_LOC_NM"),
                inaudNm=row.get("INAUD_NM"),
                inaudDt=row.get("INAUD_DT"),
                insrlNo=row.get("INSRL_NO"),
                mtrlNmNm=row.get("MTRL_NM_NM"),
                n1stItmGrpNm=row.get("N1ST_ITM_GRP_NM"),
                n2ndItmGrpNm=row.get("N2ND_ITM_GRP_NM"),
                itmCd=row.get("ITM_CD"),
                itmNm=row.get("ITM_NM"),
                itmSzNm=row.get("ITM_SZ_NM"),
                inaudQty=row.get("INAUD_QTY"),
                uomNm=row.get("UOM_NM"),
                inaudRmk=row.get("INAUD_RMK"),
                chnlCd=row.get("CHNL_CD"),
                lotNo=row.get("LOT_NO"),
            )
            for row in rows
        ]

        return InaudOutHistResponse(
            rtnCd="OK",
            rtnMsg="조회 완료",
            data=data,
        )
