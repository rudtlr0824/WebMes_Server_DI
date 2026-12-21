from sqlalchemy import text
from sqlalchemy.orm import Session

from app.schemas.inaud.inuad_dtl_del_schema import (
    InaudDtlDeleteRequest,
    InaudDtlDeleteResponse,
)


class InaudDtlDeleteService:
    """
    품목입출고 상세 삭제 서비스
    """

    @staticmethod
    def delete(
        *,
        db: Session,
        chnl_cd: str,
        usr_id: str,
        req: InaudDtlDeleteRequest,
    ) -> InaudDtlDeleteResponse:
        """
        품목입출고 상세 한 건을 삭제한다.

        삭제 키:
            CHNL_CD
            INSRL_NO
            INSRL_SEQ
        """

        # 로그인 정보 및 삭제 키값 정리
        chnl_cd = chnl_cd.strip() if chnl_cd else ""
        usr_id = usr_id.strip() if usr_id else ""
        insrl_no = req.insrlNo.strip() if req.insrlNo else ""

        # 필수값 검증
        if not chnl_cd:
            raise ValueError(
                "로그인 채널코드를 확인할 수 없습니다."
            )

        if not usr_id:
            raise ValueError(
                "로그인 사용자 ID를 확인할 수 없습니다."
            )

        if not insrl_no:
            raise ValueError(
                "수불번호는 필수입니다."
            )

        if req.insrlSeq is None:
            raise ValueError(
                "수불 상세 순번은 필수입니다."
            )

        if req.insrlSeq <= 0:
            raise ValueError(
                "수불 상세 순번은 1 이상이어야 합니다."
            )

        # 상세 삭제 프로시저 호출
        sql = text("""
            EXEC dbo.SP_INAUD_DTL_DELETE
                 @CHNL_CD      = :chnl_cd,
                 @INSRL_NO     = :insrl_no,
                 @INSRL_SEQ    = :insrl_seq,
                 @LOGIN_USR_ID = :login_usr_id
        """)

        try:
            result = db.execute(
                sql,
                {
                    "chnl_cd": chnl_cd,
                    "insrl_no": insrl_no,
                    "insrl_seq": req.insrlSeq,
                    "login_usr_id": usr_id,
                },
            )

            row = result.mappings().first()

            if row is None:
                raise RuntimeError(
                    "품목입출고 상세 삭제 결과를 확인할 수 없습니다."
                )

            # SQLAlchemy 세션 트랜잭션 확정
            db.commit()

            return InaudDtlDeleteResponse(
                rtnCd=row.get("RTN_CD"),
                rtnMsg=row.get("RTN_MSG"),
                insrlNo=row.get("INSRL_NO"),
                insrlSeq=row.get("INSRL_SEQ"),
            )

        except Exception:
            # 오류 발생 시 세션 롤백
            db.rollback()
            raise