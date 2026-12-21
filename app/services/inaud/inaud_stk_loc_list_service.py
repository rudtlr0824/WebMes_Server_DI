from sqlalchemy import text
from sqlalchemy.orm import Session

from app.schemas.inaud.inaud_stk_loc_list_schema import (
    InaudStkLocListItem,
    InaudStkLocListResponse,
)


class InaudStkLocListService:
    """
    품목별 창고 재고 조회 서비스
    """

    @staticmethod
    def get_list(
        *,
        db: Session,
        chnl_cd: str,
        itm_cd: str,
    ) -> InaudStkLocListResponse:
        """
        로그인 채널과 선택 품목을 기준으로 창고별 현재고를 조회한다.
        """

        chnl_cd = chnl_cd.strip() if chnl_cd else ""
        itm_cd = itm_cd.strip() if itm_cd else ""

        if not chnl_cd:
            raise ValueError("로그인 채널코드를 확인할 수 없습니다.")

        if not itm_cd:
            raise ValueError("품목코드는 필수입니다.")

        sql = text("""
            EXEC dbo.SP_INAUD_STK_LOC_LIST
                 @CHNL_CD = :chnl_cd,
                 @ITM_CD  = :itm_cd
        """)

        result = db.execute(
            sql,
            {
                "chnl_cd": chnl_cd,
                "itm_cd": itm_cd,
            },
        )

        rows = result.mappings().all()

        data = [
            InaudStkLocListItem(
                locCd=row.get("LOC_CD"),
                locNm=row.get("LOC_NM"),
                itmQty=row.get("ITM_QTY"),
            )
            for row in rows
        ]

        return InaudStkLocListResponse(
            rtnCd="OK",
            rtnMsg="조회 완료",
            data=data,
        )
