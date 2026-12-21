from datetime import date

from sqlalchemy import text
from sqlalchemy.orm import Session

from app.schemas.inaud.inaud_rgu_mst_list_schema import (
    InaudRguMstListItem,
    InaudRguMstListResponse,
)


class InaudRguMstListService:
    """
    발주 정입고 거래처 목록 조회 서비스
    """

    @staticmethod
    def get_list(
        *,
        db: Session,
        chnl_cd: str,
        fm_dt: date,
        to_dt: date,
    ) -> InaudRguMstListResponse:
        """
        조회기간 내 정입고 가능한 가입고 건이 존재하는 거래처를 조회한다.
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
            EXEC dbo.SP_INAUD_RGU_MST_LIST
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
            InaudRguMstListItem(
                coNo=row.get("CO_NO"),
                coNm=row.get("CO_NM"),
            )
            for row in rows
        ]

        return InaudRguMstListResponse(
            rtnCd="OK",
            rtnMsg="조회 완료",
            data=data,
        )
