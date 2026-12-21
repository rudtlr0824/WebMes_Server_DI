from sqlalchemy.orm import Session
from sqlalchemy import text

from app.schemas.sys.sys_cd_call_schema import (
    SysCdCallItem,
    SysCdCallResponse,
)


class SysCdCallService:

    @staticmethod
    def get_code_list(
        *,
        db: Session,
        chnl_cd: str,
        clss_tp_cd: str,
    ) -> SysCdCallResponse:

        # 시스템 분류코드 조회 프로시저 실행
        sql = text("""
            EXEC dbo.SP_SYS_CD_CALL
                 @CLSS_TP_CD = :clss_tp_cd,
                 @CHNL_CD    = :chnl_cd
        """)

        rows = db.execute(
            sql,
            {
                "clss_tp_cd": clss_tp_cd,
                "chnl_cd": chnl_cd,
            }
        ).fetchall()

        # 조회 결과를 Response 모델로 변환
        data = [
            SysCdCallItem(
                # 분류코드
                clssCd=row.CLSS_CD,

                # 분류명
                # DB에 NULL 데이터가 있을 수 있으므로
                # None이면 빈 문자열("")로 변환
                clssDesc=row.CLSS_DESC or "",
            )
            for row in rows
        ]

        # 응답 반환
        return SysCdCallResponse(
            rtnCd="OK",
            rtnMsg="조회 성공",
            data=data,
        )