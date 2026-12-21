from sqlalchemy import text
from sqlalchemy.orm import Session

from app.schemas.inaud.inaud_lot_stk_list_schema import (
    InaudLotStkListItem,
    InaudLotStkListResponse,
)


class InaudLotStkListService:
    """
    LOT재고 상세 조회 서비스
    """

    @staticmethod
    def get_list(
        *,
        db: Session,
        itm_cd: str,
    ) -> InaudLotStkListResponse:
        """
        선택한 품목코드를 기준으로 LOT별 재고 내역을 조회한다.
        """

        itm_cd = itm_cd.strip() if itm_cd else ""

        if not itm_cd:
            raise ValueError("품목코드는 필수입니다.")

        sql = text("""
            EXEC dbo.SP_INAUD_LOT_STK_LIST
                 @ITM_CD = :itm_cd
        """)

        result = db.execute(
            sql,
            {
                "itm_cd": itm_cd,
            },
        )

        rows = result.mappings().all()

        data = [
            InaudLotStkListItem(
                lotNo=row.get("LOT_NO"),
                inQty=row.get("IN_QTY"),
                outQty=row.get("OUT_QTY"),
                stkQty=row.get("STK_QTY"),
                inDt=row.get("IN_DT"),
                coNo=row.get("CO_NO"),
                makeLotNo=row.get("MAKE_LOT_NO"),
                coMakeNo=row.get("CO_MAKE_NO"),
                remark=row.get("REMARK"),
                scdLot=row.get("SCD_LOT"),
                itmCd=row.get("ITM_CD"),
            )
            for row in rows
        ]

        return InaudLotStkListResponse(
            rtnCd="OK",
            rtnMsg="조회 완료",
            data=data,
        )
