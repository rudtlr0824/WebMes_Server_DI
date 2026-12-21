from sqlalchemy import text
from sqlalchemy.orm import Session

from app.schemas.inaud.inaud_rgu_del_schema import (
    InaudRguDeleteRequest,
    InaudRguDeleteResponse,
)


class InaudRguDeleteService:
    """
    발주 정입고 내역 삭제 서비스
    """

    @staticmethod
    def delete(
        *,
        db: Session,
        chnl_cd: str,
        req: InaudRguDeleteRequest,
    ) -> InaudRguDeleteResponse:
        """
        채널과 정입고·발주 키로 정입고 상세 한 건을 삭제한다.
        """

        chnl_cd = chnl_cd.strip() if chnl_cd else ""
        insrl_no = req.insrlNo.strip() if req.insrlNo else ""
        ord_no = req.ordNo.strip() if req.ordNo else ""

        if not chnl_cd:
            raise ValueError("로그인 채널코드를 확인할 수 없습니다.")

        if not insrl_no:
            raise ValueError("정입고번호는 필수입니다.")

        if req.insrlSeq is None or req.insrlSeq <= 0:
            raise ValueError("정입고순번은 1 이상이어야 합니다.")

        if not ord_no:
            raise ValueError("발주번호는 필수입니다.")

        if req.ordSeq is None or req.ordSeq <= 0:
            raise ValueError("발주순번은 1 이상이어야 합니다.")

        sql = text("""
            EXEC dbo.SP_INAUD_RGU_DEL
                 @CHNL_CD   = :chnl_cd,
                 @INSRL_NO  = :insrl_no,
                 @INSRL_SEQ = :insrl_seq,
                 @ORD_NO    = :ord_no,
                 @ORD_SEQ   = :ord_seq
        """)

        try:
            result = db.execute(
                sql,
                {
                    "chnl_cd": chnl_cd,
                    "insrl_no": insrl_no,
                    "insrl_seq": req.insrlSeq,
                    "ord_no": ord_no,
                    "ord_seq": req.ordSeq,
                },
            )

            row = result.mappings().first()

            if row is None:
                raise RuntimeError("발주 정입고 내역 삭제 결과를 확인할 수 없습니다.")

            db.commit()

            return InaudRguDeleteResponse(
                rtnCd=row.get("RTN_CD"),
                rtnMsg=row.get("RTN_MSG"),
                insrlNo=row.get("INSRL_NO"),
                insrlSeq=row.get("INSRL_SEQ"),
                ordNo=row.get("ORD_NO"),
                ordSeq=row.get("ORD_SEQ"),
            )

        except Exception:
            db.rollback()
            raise
