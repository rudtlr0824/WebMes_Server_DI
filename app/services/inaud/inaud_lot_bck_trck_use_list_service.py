from sqlalchemy import text
from sqlalchemy.orm import Session

from app.schemas.inaud.inaud_lot_bck_trck_use_list_schema import (
    InaudLotBckTrckUseListItem,
    InaudLotBckTrckUseListResponse,
)


class InaudLotBckTrckUseListService:
    """
    LOT 역추적 사용 작업지시 실적 조회 서비스
    """

    @staticmethod
    def get_list(
        *,
        db: Session,
        chnl_cd: str,
        itm_cd: str,
        lot_no: str,
    ) -> InaudLotBckTrckUseListResponse:
        """
        선택한 품목과 LOT가 사용된 작업지시 실적정보를 조회한다.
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
            EXEC dbo.SP_INAUD_LOT_BCK_TRCK_USE_LIST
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
            InaudLotBckTrckUseListItem(
                coNm=row.get("CO_NM"),
                slRlseNo=row.get("SL_RLSE_NO"),
                lotDivNo=row.get("LOT_DIV_NO"),
                itmCd=row.get("ITM_CD"),
                itmNm=row.get("ITM_NM"),
                itmSzNm=row.get("ITM_SZ_NM"),
                inaudQty=row.get("INAUD_QTY"),
            )
            for row in rows
        ]

        return InaudLotBckTrckUseListResponse(
            rtnCd="OK",
            rtnMsg="조회 완료",
            data=data,
        )
