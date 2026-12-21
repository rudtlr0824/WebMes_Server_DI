from sqlalchemy import text
from sqlalchemy.orm import Session

from app.schemas.inaud.inaud_lot_bck_trck_lot_list_schema import (
    InaudLotBckTrckLotListItem,
    InaudLotBckTrckLotListResponse,
)


class InaudLotBckTrckLotListService:
    """
    LOT 역추적 보유 LOT 조회 서비스
    """

    @staticmethod
    def get_list(
        *,
        db: Session,
        itm_cd: str,
    ) -> InaudLotBckTrckLotListResponse:
        """
        선택한 품목코드를 기준으로 LOT별 수량과 입고일자를 조회한다.
        """

        itm_cd = itm_cd.strip() if itm_cd else ""

        if not itm_cd:
            raise ValueError("품목코드는 필수입니다.")

        sql = text("""
            EXEC dbo.SP_INAUD_LOT_BCK_TRCK_LOT_LIST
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
            InaudLotBckTrckLotListItem(
                lotNo=row.get("LOT_NO"),
                inQty=row.get("IN_QTY"),
                outQty=row.get("OUT_QTY"),
                stkQty=row.get("STK_QTY"),
                inDt=row.get("IN_DT"),
            )
            for row in rows
        ]

        return InaudLotBckTrckLotListResponse(
            rtnCd="OK",
            rtnMsg="조회 완료",
            data=data,
        )
