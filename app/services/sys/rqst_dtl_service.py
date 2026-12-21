from sqlalchemy.orm import Session
from sqlalchemy import text
from app.schemas.sys.rqst_dtl_schema import (
    RqstDetailItem,
    RqstDetailResponse,
)
from app.services.sys.ntc_file_service import NtcFileService


class RqstDetailService:
    """
    개발요청사항 상세 Service
    - PK(NTC_NO) 기준 조회
    """
    @staticmethod
    def get_rqst_detail(
        *,
        db: Session,
        chnl_cd: str,
        ntc_no: int,
    ) -> RqstDetailResponse:

        sql = text("""
            EXEC dbo.SP_SYS_RQST_DETAIL
                 @CHNL_CD = :chnl_cd,
                 @NTC_NO  = :ntc_no
        """)

        row = db.execute(
            sql,
            {
                "chnl_cd": chnl_cd,
                "ntc_no": ntc_no,
            }
        ).fetchone()
        
        # 조회 결과 없음
        if not row:
            return RqstDetailResponse(
                rtnCd="NO_DATA",
                rtnMsg="조회 데이터가 없습니다.",
                data=None,
            )

        has_file = bool(row.HAS_FILE)

        return RqstDetailResponse(
            rtnCd="OK",
            rtnMsg="조회 성공",
            data=RqstDetailItem(
                creUsrNm=row.CRE_USR_NM,
                creDt=row.CRE_DT,
                updDt=row.UPD_DT,
                subjDesc=row.SUBJ_DESC,
                ntcAnsDesc=row.NTC_ANS_DESC,
                ansUsrId=row.ANS_USR_ID,
                ansUsrNm=row.ANS_USR_NM,
                ansCreDt=row.ANS_CRE_DT,
                ansUpdDt=row.ANS_UPD_DT,
                ntcStsCd=row.NTC_STS_CD,
                ntcStsNm=row.NTC_STS_NM,
                hasFile=has_file,
                fileNm=row.FILE_NM if has_file else None,
                downloadUrl=(
                    f"/sys/request/{ntc_no}/download" if has_file else None
                ),
            ),
        )

    @staticmethod
    def download_rqst_file(
        *,
        db: Session,
        chnl_cd: str,
        ntc_no: int,
    ):
        return NtcFileService.download(
            db=db,
            chnl_cd=chnl_cd,
            ntc_cd="B",
            ntc_no=ntc_no,
        )
