from sqlalchemy.orm import Session
from sqlalchemy import text
from app.schemas.cd.bom_del_schema import BomDeleteResponse


class BomDeleteService:

    @staticmethod
    def delete_bom(
        *,
        db: Session,
        chnl_cd: str,
        assy_cd: str,
        cmpo_cd: str,
        assy_seq: int,
    ) -> BomDeleteResponse:

        sql = text("""
            EXEC dbo.SP_CD_BOM_DELETE
                 @CHNL_CD = :chnl_cd,
                 @ASSY_CD = :assy_cd,
                 @CMPO_CD = :cmpo_cd,
                 @ASSY_SEQ = :assy_seq
        """)

        result = db.execute(sql, {
            "chnl_cd": chnl_cd,
            "assy_cd": assy_cd,
            "cmpo_cd": cmpo_cd,
            "assy_seq": assy_seq,
        })

        row = result.fetchone()
        db.commit()

        return BomDeleteResponse(
            result=row.RESULT,
            message=row.MESSAGE,
        )