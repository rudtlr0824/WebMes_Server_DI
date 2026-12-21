from sqlalchemy import text
from sqlalchemy.orm import Session

from app.schemas.inaud.inaud_mrp_list_schema import (
    InaudMrpListItem,
    InaudMrpListResponse,
)


class InaudMrpListService:
    """
    작업지시별 BOM 소요량 조회 서비스
    """

    @staticmethod
    def get_list(
        *,
        db: Session,
        chnl_cd: str,
        ord_no: str,
        ord_seq: int,
    ) -> InaudMrpListResponse:
        """
        작업지시번호와 순번에 해당하는 BOM 소요량을 조회한다.
        """

        chnl_cd = chnl_cd.strip() if chnl_cd else ""
        ord_no = ord_no.strip() if ord_no else ""

        if not chnl_cd:
            raise ValueError(
                "로그인 채널코드를 확인할 수 없습니다."
            )

        if not ord_no:
            raise ValueError(
                "작업지시번호는 필수입니다."
            )

        if ord_seq is None:
            raise ValueError(
                "작업지시순번은 필수입니다."
            )

        sql = text("""
            EXEC dbo.SP_INAUD_MRP_LIST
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
            InaudMrpListItem(
                itmCd=row.get("ITM_CD"),
                itmNm=row.get("ITM_NM"),
                itmSzNm=row.get("ITM_SZ_NM"),
                reqQty=row.get("REQ_QTY"),
                outQty=row.get("OUT_QTY"),
                rmnQty=row.get("RMN_QTY"),
                n1stItmGrpNm=row.get("N1ST_ITM_GRP_NM"),
                mtrlNmNm=row.get("MTRL_NM_NM"),
                itmQty=row.get("ITM_QTY"),
            )
            for row in rows
        ]

        return InaudMrpListResponse(
            rtnCd="OK",
            rtnMsg="조회 완료",
            data=data,
        )
