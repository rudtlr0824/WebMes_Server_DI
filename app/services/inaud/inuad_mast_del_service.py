from sqlalchemy import text
from sqlalchemy.orm import Session

from app.schemas.inaud.inuad_mast_del_schema import (
    InaudMastDeleteRequest,
    InaudMastDeleteResponse,
)


class InaudMastDeleteService:
    """
    품목입출고 마스터 삭제 서비스
    """

    @staticmethod
    def delete(
        *,
        db: Session,
        chnl_cd: str,
        usr_id: str,
        req: InaudMastDeleteRequest,
    ) -> InaudMastDeleteResponse:
        """
        품목입출고 마스터를 삭제한다.

        chnl_cd:
            로그인 사용자의 채널코드

        usr_id:
            로그인 사용자 ID

        req:
            삭제할 수불번호가 담긴 요청 데이터
        """

        # 로그인 정보와 삭제 키값의 앞뒤 공백 제거
        chnl_cd = chnl_cd.strip() if chnl_cd else ""
        usr_id = usr_id.strip() if usr_id else ""
        insrl_no = req.insrlNo.strip() if req.insrlNo else ""

        # 로그인 정보 검증
        if not chnl_cd:
            raise ValueError(
                "로그인 채널코드를 확인할 수 없습니다."
            )

        if not usr_id:
            raise ValueError(
                "로그인 사용자 ID를 확인할 수 없습니다."
            )

        # 삭제 키값 검증
        if not insrl_no:
            raise ValueError(
                "수불번호는 필수입니다."
            )

        # 품목입출고 마스터 삭제 프로시저 호출
        sql = text("""
            EXEC dbo.SP_INAUD_MAST_DELETE
                 @CHNL_CD      = :chnl_cd,
                 @INSRL_NO     = :insrl_no,
                 @LOGIN_USR_ID = :login_usr_id
        """)

        try:
            result = db.execute(
                sql,
                {
                    "chnl_cd": chnl_cd,
                    "insrl_no": insrl_no,
                    "login_usr_id": usr_id,
                },
            )

            # 프로시저의 SELECT 반환 결과를 컬럼명 기준으로 조회
            row = result.mappings().first()

            if row is None:
                raise RuntimeError(
                    "품목입출고 마스터 삭제 결과를 "
                    "확인할 수 없습니다."
                )

            # SQLAlchemy 세션 트랜잭션 확정
            db.commit()

            return InaudMastDeleteResponse(
                rtnCd=row.get("RTN_CD"),
                rtnMsg=row.get("RTN_MSG"),
                insrlNo=row.get("INSRL_NO"),
            )

        except Exception:
            # 프로시저 실행 또는 응답 변환 중 오류 발생 시 롤백
            db.rollback()
            raise