from sqlalchemy import text
from sqlalchemy.orm import Session

from app.schemas.inaud.inaud_lot_stk_list_dtl_schema import (
    InaudLotStkListDtlItem,
    InaudLotStkListDtlResponse,
)


class InaudLotStkListDtlService:
    """
    LOT재고 수불내역 조회 서비스
    """

    @staticmethod
    def get_list(
        *,
        db: Session,
        chnl_cd: str,
        itm_cd: str,
        lot_no: str,
    ) -> InaudLotStkListDtlResponse:
        """
        선택한 품목과 LOT번호를 기준으로 수불내역을 조회한다.
        """

        chnl_cd = chnl_cd.strip() if chnl_cd else ""
        itm_cd = itm_cd.strip() if itm_cd else ""
        lot_no = lot_no.strip() if lot_no else ""

        if not chnl_cd:
            raise ValueError("로그인 채널코드를 확인할 수 없습니다.")

        if not itm_cd:
            raise ValueError("품목코드는 필수입니다.")

        if not lot_no:
            raise ValueError("LOT번호는 필수입니다.")

        sql = text("""
            EXEC dbo.SP_INAUD_LOT_STK_LIST_DTL
                 @CHNL_CD = :chnl_cd,
                 @ITM_CD  = :itm_cd,
                 @LOT_NO  = :lot_no
        """)

        result = db.execute(
            sql,
            {
                "chnl_cd": chnl_cd,
                "itm_cd": itm_cd,
                "lot_no": lot_no,
            },
        )

        rows = result.mappings().all()

        data = [
            InaudLotStkListDtlItem(
                inaudDt=row.get("INAUD_DT"),
                inQty=row.get("IN_QTY"),
                outQty=row.get("OUT_QTY"),
                stkQty=row.get("STK_QTY"),
                coNm=row.get("CO_NM"),
            )
            for row in rows
        ]

        return InaudLotStkListDtlResponse(
            rtnCd="OK",
            rtnMsg="조회 완료",
            data=data,
        )
