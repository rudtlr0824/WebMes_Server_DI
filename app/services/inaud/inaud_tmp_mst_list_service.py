from datetime import date

from sqlalchemy import text
from sqlalchemy.orm import Session

from app.schemas.inaud.inaud_tmp_mst_list_schema import (
    InaudTmpMstListItem,
    InaudTmpMstListResponse,
)


class InaudTmpMstListService:
    """
    발주 가입고 거래처 목록 조회 서비스
    """

    @staticmethod
    def get_list(
        *,
        db: Session,
        chnl_cd: str,
        fm_dt: date,
        to_dt: date,
    ) -> InaudTmpMstListResponse:
        """
        조회기간 내 추가 가입고가 가능한 발주의 거래처를 조회한다.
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
            EXEC dbo.SP_INAUD_TMP_MST_LIST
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
            InaudTmpMstListItem(
                coNo=row.get("CO_NO"),
                coNm=row.get("CO_NM"),
                chnlCd=row.get("CHNL_CD"),
            )
            for row in rows
        ]

        return InaudTmpMstListResponse(
            rtnCd="OK",
            rtnMsg="조회 완료",
            data=data,
        )
