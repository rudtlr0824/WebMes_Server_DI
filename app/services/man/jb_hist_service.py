from datetime import date

from sqlalchemy import text
from sqlalchemy.orm import Session

from app.schemas.man.jb_hist_schema import JbHistItem, JbHistResponse


class JbHistService:
    @staticmethod
    def _empty_to_none(value: str | None) -> str | None:
        if value is None:
            return None

        value = value.strip()

        if value == "" or value.lower() in ("null", "none", "undefined"):
            return None

        return value

    @staticmethod
    def get_history(
        *,
        db: Session,
        chnl_cd: str,
        fm_dt: date,
        to_dt: date,
        search: str | None = None,
    ) -> JbHistResponse:
        chnl_cd = chnl_cd.strip() if chnl_cd else ""
        search = JbHistService._empty_to_none(search)

        if not chnl_cd:
            raise ValueError("로그인 채널코드를 확인할 수 없습니다.")

        if fm_dt is None:
            raise ValueError("조회 시작일은 필수입니다.")

        if to_dt is None:
            raise ValueError("조회 종료일은 필수입니다.")

        if fm_dt > to_dt:
            raise ValueError("조회 시작일은 종료일보다 클 수 없습니다.")

        sql = text("""
            EXEC dbo.SP_JB_HIST
                 @CHNL_CD = :chnl_cd,
                 @FM_DT   = :fm_dt,
                 @TO_DT   = :to_dt,
                 @SEARCH  = :search
        """)

        result = db.execute(
            sql,
            {
                "chnl_cd": chnl_cd,
                "fm_dt": fm_dt.isoformat(),
                "to_dt": to_dt.isoformat(),
                "search": search,
            },
        )

        rows = result.mappings().all()
        data = [
            JbHistItem(
                ordDt=row.get("ORD_DT"),
                jbOrdNo=row.get("JB_ORD_NO"),
                jbStatus=row.get("JB_STATUS"),
                itmCd=row.get("ITM_CD"),
                itmNm=row.get("ITM_NM"),
                itmSzNm=row.get("ITM_SZ_NM"),
                uomNm=row.get("UOM_NM"),
                ordNo=row.get("ORD_NO"),
                ordQty=row.get("ORD_QTY"),
                prodQty=row.get("PROD_QTY"),
                coNm=row.get("CO_NM"),
                remark=row.get("REMARK"),
            )
            for row in rows
        ]

        return JbHistResponse(
            rtnCd="OK",
            rtnMsg="조회 완료",
            data=data,
        )
