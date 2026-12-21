from datetime import datetime

from sqlalchemy import text
from sqlalchemy.orm import Session

from app.schemas.inaud.inaud_stk_dtl_list_schema import (
    InaudStkDtlListItem,
    InaudStkDtlListResponse,
)


class InaudStkDtlListService:
    """
    현재고 수불내역 상세 조회 서비스
    """

    @staticmethod
    def _empty_to_none(value: str | None) -> str | None:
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
        itm_cd: str,
        loc_cd: str | None = None,
        fm_dt: str,
    ) -> InaudStkDtlListResponse:
        """
        선택 품목과 창고의 전월이월 및 시작월 이후 수불내역을 조회한다.
        """

        chnl_cd = chnl_cd.strip() if chnl_cd else ""
        itm_cd = itm_cd.strip() if itm_cd else ""
        loc_cd = InaudStkDtlListService._empty_to_none(loc_cd)
        fm_dt = fm_dt.strip() if fm_dt else ""

        if not chnl_cd:
            raise ValueError("로그인 채널코드를 확인할 수 없습니다.")

        if not itm_cd:
            raise ValueError("품목코드는 필수입니다.")

        if len(fm_dt) != 6 or not fm_dt.isdigit():
            raise ValueError("조회 시작월은 YYYYMM 형식이어야 합니다.")

        try:
            datetime.strptime(fm_dt, "%Y%m")
        except ValueError as exc:
            raise ValueError("유효한 조회 시작월을 입력해 주세요.") from exc

        sql = text("""
            EXEC dbo.SP_INAUD_STK_DTL_LIST
                 @CHNL_CD = :chnl_cd,
                 @ITM_CD  = :itm_cd,
                 @LOC_CD  = :loc_cd,
                 @FM_DT   = :fm_dt
        """)

        result = db.execute(
            sql,
            {
                "chnl_cd": chnl_cd,
                "itm_cd": itm_cd,
                "loc_cd": loc_cd,
                "fm_dt": fm_dt,
            },
        )

        rows = result.mappings().all()

        data = [
            InaudStkDtlListItem(
                inaudDt=row.get("INAUD_DT"),
                inaudCd=row.get("INAUD_CD"),
                inaudNm=row.get("INAUD_NM"),
                befQty=row.get("BEF_QTY"),
                inQty=row.get("IN_QTY"),
                outQty=row.get("OUT_QTY"),
                locCd=row.get("LOC_CD"),
                locNm=row.get("LOC_NM"),
                coNo=row.get("CO_NO"),
                stkQty=row.get("STK_QTY"),
                coNm=row.get("CO_NM"),
                inaudRmk=row.get("INAUD_RMK"),
            )
            for row in rows
        ]

        return InaudStkDtlListResponse(
            rtnCd="OK",
            rtnMsg="조회 완료",
            data=data,
        )
