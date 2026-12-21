from sqlalchemy import text
from sqlalchemy.orm import Session

from app.schemas.inaud.inuad_mast_ins_schema import (
    InaudMastInsertRequest,
    InaudMastInsertResponse,
)


class InaudMastInsertService:
    """
    품목 입출고 마스터 추가 서비스
    """

    @staticmethod
    def insert(
        *,
        db: Session,
        chnl_cd: str,
        usr_id: str,
        req: InaudMastInsertRequest,
    ) -> InaudMastInsertResponse:
        """
        품목 입출고 마스터를 추가한다.

        chnl_cd:
            로그인 사용자의 채널코드

        usr_id:
            로그인 사용자 ID

        req:
            품목 입출고 마스터 등록 요청 데이터
        """

        chnl_cd = chnl_cd.strip() if chnl_cd else ""
        usr_id = usr_id.strip() if usr_id else ""

        if not chnl_cd:
            raise ValueError("로그인 채널코드를 확인할 수 없습니다.")

        if not usr_id:
            raise ValueError("로그인 사용자 ID를 확인할 수 없습니다.")

        sql = text("""
            EXEC dbo.SP_INAUD_MAST_INSERT
                 @CHNL_CD      = :chnl_cd,
                 @INAUD_DT     = :inaud_dt,
                 @ORD_TP_CD    = :ord_tp_cd,
                 @RQST_EMPE_ID = :rqst_empe_id,
                 @IO_CD        = :io_cd,
                 @CO_CD        = :co_cd,
                 @XCH_RT       = :xch_rt,
                 @INAUD_RMK    = :inaud_rmk,
                 @AREA_CD      = :area_cd,
                 @INAUD_ORG_NO = :inaud_org_no,
                 @LOT_NO       = :lot_no,
                 @NXT_MON_CD   = :nxt_mon_cd,
                 @LOGIN_USR_ID = :login_usr_id
        """)

        try:
            result = db.execute(
                sql,
                {
                    "chnl_cd": chnl_cd,
                    "inaud_dt": req.inaudDt,
                    "ord_tp_cd": req.ordTpCd,
                    "rqst_empe_id": req.rqstEmpeId,
                    "io_cd": req.ioCd,
                    "co_cd": req.coCd,
                    "xch_rt": req.xchRt,
                    "inaud_rmk": req.inaudRmk,
                    "area_cd": req.areaCd,
                    "inaud_org_no": req.inaudOrgNo,
                    "lot_no": req.lotNo,
                    "nxt_mon_cd": req.nxtMonCd,
                    "login_usr_id": usr_id,
                },
            )

            row = result.mappings().first()

            if row is None:
                raise RuntimeError(
                    "품목 입출고 마스터 등록 결과를 확인할 수 없습니다."
                )

            # 프로시저 내부 INSERT 내용을 실제 DB에 반영한다.
            db.commit()

            return InaudMastInsertResponse(
                rtnCd=row.get("RTN_CD"),
                rtnMsg=row.get("RTN_MSG"),
                insrlNo=row.get("INSRL_NO"),
                ioCd=row.get("IO_CD"),
            )

        except Exception:
            # 오류 발생 시 현재 세션에서 실행된 내용을 취소한다.
            db.rollback()
            raise