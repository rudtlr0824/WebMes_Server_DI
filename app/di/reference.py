"""회사별 품목·거래처 선택 목록. 조회와 저장은 같은 목록을 사용한다."""
from sqlalchemy import select, text

from .schema import access


# 이전 MES 원장은 참조 무결성을 위해 보존하고, 이관 전 생성된 코드만 목록에서 제외한다.
LEGACY_SOURCES = {
    "itmCd": ("TB_CD_ITM", "ITM_CD"), "coNo": ("TB_CD_CO", "CO_NO"),
    "itmGrpCd": ("TB_CD_ITM_GRP", "ITM_GRP_CD"), "carTpCd": ("TB_CD_CAR_TP", "CAR_TP_CD"),
    "prodEqNo": ("TB_PROD_EQ", "PROD_EQ_NO"), "routCd": ("TB_PROD_ROUT", "ROUT_CD"),
    "moldNo": ("TB_PROD_MOLD_CD", "MOLD_NO"),
    "expt_dt": ("TB_PROD_MON_CLD", "CONVERT(varchar(10),EXPT_DT,23)"),
}


def legacy_codes(s, key):
    if s.db.get_bind().dialect.name != "mssql":
        return []
    table, field = LEGACY_SOURCES[key]
    stmt = text(f"SELECT {field} FROM dbo.{table} WHERE CHNL_CD=:ch AND CRE_DT<'20261228'")
    return [str(k).strip().upper() for k in s.db.scalars(stmt, {"ch":s.channel}) if k]


def master_options(s, target):
    if target in ("owner", "approver"):
        stmt = select(access.c.usr_id).where(access.c.CHNL_CD == s.channel)
        if target == "approver":
            stmt = stmt.where(access.c.role != "read")
        return [dict(value=v, label=v) for v in sorted(s.db.scalars(stmt))]
    parts = target in ("제품", "자재")
    options = {}
    if s.db.get_bind().dialect.name == "mssql":
        hidden = set(legacy_codes(s, "itmCd" if parts else "coNo"))
        if parts:
            from app.services.cd.cd_itm_call_service import CdItmCallService
            for p in CdItmCallService.get_cd_itm_call(db=s.db, chnl_cd=s.channel).data:
                if p.itmCd and p.deltFlg != "Y" and p.itmCd.strip().upper() not in hidden:
                    options[p.itmCd.strip().upper()] = dict(name=p.itmNm, spec=p.itmSzNm)
        else:
            from app.services.cd.cd_co_call_service import CdCoCallService
            for p in CdCoCallService.get_cd_co_call(db=s.db, chnl_cd=s.channel).data:
                if p.coNo and p.coNo.strip().upper() not in hidden:
                    options[p.coNo.strip().upper()] = dict(name=p.coNm)
    for p in s.all("parts" if parts else "partners"):
        if p["kind"] in (target, "공용"):
            options[p["code"]] = {k: p.get(k) for k in ("name", "unit", "spec")}
    return [dict(value=k, label=" · ".join(filter(None, (k, v["name"], v.get("spec")))), **v)
            for k, v in options.items()]


def lookup(key, field):
    if field in ("owner", "approver"):
        return field
    if field == "customer":
        return "고객사"
    if field == "vendor":
        return "공급사"
    if field == "code":
        return {"products": "제품", "items": "자재"}.get(key)
    return None
