from sqlalchemy import text
from sqlalchemy.orm import Session

from app.schemas.inaud.inuad_mast_upd_schema import (
    InaudMastUpdateRequest,
    InaudMastUpdateResponse,
)


class InaudMastUpdateService:
    """
    품목입출고 마스터 수정 서비스
    """

    @staticmethod
    def _empty_to_none(value: str | None) -> str | None:
        """
        빈 문자열 또는 문자열 형태의 null을
        실제 Python None으로 변환한다.
        """

        if value is None:
            return None

        value = value.strip()

        if (
            value == ""
            or value.lower() in (
                "null",
                "none",
                "undefined",
            )
        ):
            return None

        return value


    @staticmethod
    def update(
        *,
        db: Session,
        chnl_cd: str,
        usr_id: str,
        req: InaudMastUpdateRequest,
    ) -> InaudMastUpdateResponse:
        """
        품목입출고 마스터 수정

        chnl_cd:
            로그인 사용자의 채널코드

        usr_id:
            로그인 사용자 ID

        req:
            품목입출고 마스터 수정 요청
        """

        # 로그인 정보 정리
        chnl_cd = chnl_cd.strip() if chnl_cd else ""
        usr_id = usr_id.strip() if usr_id else ""

        # 키값 및 입출고 구분 정리
        insrl_no = req.insrlNo.strip() if req.insrlNo else ""
        io_cd = req.ioCd.strip().upper() if req.ioCd else ""

        # 로그인 정보 검증
        if not chnl_cd:
            raise ValueError(
                "로그인 채널코드를 확인할 수 없습니다."
            )

        if not usr_id:
            raise ValueError(
                "로그인 사용자 ID를 확인할 수 없습니다."
            )

        # 수정 대상 키값 검증
        if not insrl_no:
            raise ValueError("수불번호는 필수입니다.")

        if io_cd not in ("I", "O"):
            raise ValueError(
                "입출고 구분코드는 I 또는 O만 입력할 수 있습니다."
            )

        # 저장 프로시저 호출
        sql = text("""
            EXEC dbo.SP_INAUD_MAST_UPDATE
                 @CHNL_CD      = :chnl_cd,
                 @INSRL_NO     = :insrl_no,
                 @INAUD_DT     = :inaud_dt,
                 @ORD_TP_CD    = :ord_tp_cd,
                 @RQST_EMPE_ID = :rqst_empe_id,
                 @IO_CD        = :io_cd,
                 @CO_CD        = :co_cd,
                 @INAUD_CLZ_DT = :inaud_clz_dt,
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
                    "insrl_no": insrl_no,
                    "inaud_dt": req.inaudDt,

                    "ord_tp_cd": (
                        InaudMastUpdateService._empty_to_none(
                            req.ordTpCd
                        )
                    ),

                    "rqst_empe_id": (
                        InaudMastUpdateService._empty_to_none(
                            req.rqstEmpeId
                        )
                    ),

                    "io_cd": io_cd,

                    "co_cd": (
                        InaudMastUpdateService._empty_to_none(
                            req.coCd
                        )
                    ),

                    "inaud_clz_dt": req.inaudClzDt,
                    "xch_rt": req.xchRt,

                    "inaud_rmk": (
                        InaudMastUpdateService._empty_to_none(
                            req.inaudRmk
                        )
                    ),

                    "area_cd": (
                        InaudMastUpdateService._empty_to_none(
                            req.areaCd
                        )
                    ),

                    "inaud_org_no": (
                        InaudMastUpdateService._empty_to_none(
                            req.inaudOrgNo
                        )
                    ),

                    "lot_no": (
                        InaudMastUpdateService._empty_to_none(
                            req.lotNo
                        )
                    ),

                    "nxt_mon_cd": (
                        InaudMastUpdateService._empty_to_none(
                            req.nxtMonCd
                        )
                    ),

                    "login_usr_id": usr_id,
                },
            )

            row = result.mappings().first()

            if row is None:
                raise RuntimeError(
                    "품목입출고 마스터 수정 결과를 "
                    "확인할 수 없습니다."
                )

            # SQLAlchemy 세션 트랜잭션 확정
            db.commit()

            return InaudMastUpdateResponse(
                rtnCd=row.get("RTN_CD"),
                rtnMsg=row.get("RTN_MSG"),
                insrlNo=row.get("INSRL_NO"),
                ioCd=row.get("IO_CD"),
            )

        except Exception:
            # 오류 발생 시 SQLAlchemy 세션 롤백
            db.rollback()
            raise