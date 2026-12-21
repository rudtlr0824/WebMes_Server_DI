from sqlalchemy import text
from sqlalchemy.orm import Session

from app.schemas.inaud.inaud_lot_pre_trck_prod_list_schema import (
    InaudLotPreTrckProdListItem,
    InaudLotPreTrckProdListResponse,
)


class InaudLotPreTrckProdListService:
    """
    LOT 정추적 작업지시 조회 서비스
    """

    @staticmethod
    def get_list(
        *,
        db: Session,
        chnl_cd: str,
        sl_rlse_no: str,
    ) -> InaudLotPreTrckProdListResponse:
        """
        로그인 채널과 선택한 수주번호를 기준으로 작업지시 내역을 조회한다.
        """

        chnl_cd = chnl_cd.strip() if chnl_cd else ""
        sl_rlse_no = sl_rlse_no.strip() if sl_rlse_no else ""

        if not chnl_cd:
            raise ValueError("로그인 채널코드를 확인할 수 없습니다.")

        if not sl_rlse_no:
            raise ValueError("수주번호는 필수입니다.")

        sql = text("""
            EXEC dbo.SP_INAUD_LOT_PRE_TRCK_PROD_LIST
                 @CHNL_CD    = :chnl_cd,
                 @SL_RLSE_NO = :sl_rlse_no
        """)

        result = db.execute(
            sql,
            {
                "chnl_cd": chnl_cd,
                "sl_rlse_no": sl_rlse_no,
            },
        )

        rows = result.mappings().all()

        data = [
            InaudLotPreTrckProdListItem(
                chnlCd=row.get("CHNL_CD"),
                lotDivNo=row.get("LOT_DIV_NO"),
                lotDivSeq=row.get("LOT_DIV_SEQ"),
                itmCd=row.get("ITM_CD"),
                itmNm=row.get("ITM_NM"),
                itmSzNm=row.get("ITM_SZ_NM"),
                lotDivQty=row.get("LOT_DIV_QTY"),
                lotDivRmk=row.get("LOT_DIV_RMK"),
                prodOrdNo=row.get("PROD_ORD_NO"),
                ordNo=row.get("ORD_NO"),
                ordSeq=row.get("ORD_SEQ"),
            )
            for row in rows
        ]

        return InaudLotPreTrckProdListResponse(
            rtnCd="OK",
            rtnMsg="조회 완료",
            data=data,
        )
