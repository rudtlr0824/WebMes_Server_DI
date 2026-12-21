from sqlalchemy import text
from sqlalchemy.orm import Session

from app.schemas.inaud.inaud_lot_pre_trck_lot_list_schema import (
    InaudLotPreTrckLotListItem,
    InaudLotPreTrckLotListResponse,
)


class InaudLotPreTrckLotListService:
    """
    LOT 정추적 사용 LOT 조회 서비스
    """

    @staticmethod
    def get_list(
        *,
        db: Session,
        chnl_cd: str,
        ord_no: str,
        ord_seq: int,
    ) -> InaudLotPreTrckLotListResponse:
        """
        선택한 작업지시의 주문번호와 순번을 기준으로 사용 LOT 내역을 조회한다.
        """

        chnl_cd = chnl_cd.strip() if chnl_cd else ""
        ord_no = ord_no.strip() if ord_no else ""

        if not chnl_cd:
            raise ValueError("로그인 채널코드를 확인할 수 없습니다.")

        if not ord_no:
            raise ValueError("주문/수주번호는 필수입니다.")

        if ord_seq is None:
            raise ValueError("주문/수주순번은 필수입니다.")

        sql = text("""
            EXEC dbo.SP_INAUD_LOT_PRE_TRCK_LOT_LIST
                 @CHNL_CD = :chnl_cd,
                 @ORD_NO  = :ord_no,
                 @ORD_SEQ = :ord_seq
        """)

        result = db.execute(
            sql,
            {
                "chnl_cd": chnl_cd,
                "ord_no": ord_no,
                "ord_seq": ord_seq,
            },
        )

        rows = result.mappings().all()

        data = [
            InaudLotPreTrckLotListItem(
                itmCd=row.get("ITM_CD"),
                itmNm=row.get("ITM_NM"),
                itmSzNm=row.get("ITM_SZ_NM"),
                inaudDt=row.get("INAUD_DT"),
                inaudQty=row.get("INAUD_QTY"),
                lotNo=row.get("LOT_NO"),
                inDt=row.get("IN_DT"),
            )
            for row in rows
        ]

        return InaudLotPreTrckLotListResponse(
            rtnCd="OK",
            rtnMsg="조회 완료",
            data=data,
        )
