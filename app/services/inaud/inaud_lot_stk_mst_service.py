from sqlalchemy import text
from sqlalchemy.orm import Session

from app.schemas.inaud.inaud_lot_stk_mst_schema import (
    InaudLotStkMstItem,
    InaudLotStkMstResponse,
)


class InaudLotStkMstService:
    """
    품목별 LOT 재고 마스터 조회 서비스
    """

    @staticmethod
    def get_list(
        *,
        db: Session,
        chnl_cd: str,
    ) -> InaudLotStkMstResponse:
        """
        로그인 채널을 기준으로 품목별 LOT 현재재고 합계를 조회한다.
        """

        chnl_cd = chnl_cd.strip() if chnl_cd else ""

        if not chnl_cd:
            raise ValueError("로그인 채널코드를 확인할 수 없습니다.")

        sql = text("""
            EXEC dbo.SP_INAUD_LOT_STK_MST
                 @CHNL_CD = :chnl_cd
        """)

        result = db.execute(
            sql,
            {
                "chnl_cd": chnl_cd,
            },
        )

        rows = result.mappings().all()

        data = [
            InaudLotStkMstItem(
                itmCd=row.get("ITM_CD"),
                itmNm=row.get("ITM_NM"),
                itmSzNm=row.get("ITM_SZ_NM"),
                stkQty=row.get("STK_QTY"),
            )
            for row in rows
        ]

        return InaudLotStkMstResponse(
            rtnCd="OK",
            rtnMsg="조회 완료",
            data=data,
        )
