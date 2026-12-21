from typing import List

from sqlalchemy.orm import Session
from sqlalchemy import text

from app.schemas.sys.sys_usr_pgm_upd_schema import (
    SysUsrPgmUpdateRequest,
    SysUsrPgmUpdateResponse,
)


class SysUsrPgmUpdateService:

    @staticmethod
    def update_user_program(
        *,
        db: Session,
        chnl_cd: str,
        login_usr_id: str,
        payload: List[SysUsrPgmUpdateRequest],
    ) -> SysUsrPgmUpdateResponse:
        """
        사용자 메뉴 권한 일괄 저장 서비스

        - 프론트에서 배열 형태로 넘어온 권한 목록을 반복 처리
        - SP_SYS_USR_PGM_INS 프로시저 호출
        - 해당 권한이 이미 있으면 UPDATE
        - 해당 권한이 없으면 INSERT
        """

        # 주의:
        # SP_SYS_USR_PGM_UPD는 UPDATE만 수행하므로
        # 데이터가 없으면 저장되지 않음.
        #
        # SP_SYS_USR_PGM_INS는 내부에서
        # IF EXISTS 후 UPDATE / INSERT를 모두 처리하므로
        # 일괄 저장 API에서는 이 프로시저를 사용하는 것이 맞음.
        sql = text("""
            EXEC dbo.SP_SYS_USR_PGM_INS
                 @USR_ID       = :usr_id,
                 @MDL_ID       = :mdl_id,
                 @VIS_FLG      = :vis_flg,
                 @UPD_FLG      = :upd_flg,
                 @LOGIN_USR_ID = :login_usr_id,
                 @CHNL_CD      = :chnl_cd
        """)

        try:
            # 배열로 넘어온 권한 목록을 한 건씩 저장
            for item in payload:
                db.execute(
                    sql,
                    {
                        "usr_id": item.usrId,
                        "mdl_id": item.mdlId,
                        "vis_flg": item.visFlg,
                        "upd_flg": item.updFlg,
                        "login_usr_id": login_usr_id,
                        "chnl_cd": chnl_cd,
                    },
                )

            # 전체 권한 저장이 모두 성공했을 때만 commit
            db.commit()

            return SysUsrPgmUpdateResponse(
                result=1,
                message="사용자 메뉴 권한이 저장되었습니다.",
            )

        except Exception:
            # 중간에 한 건이라도 실패하면 전체 rollback
            db.rollback()
            raise