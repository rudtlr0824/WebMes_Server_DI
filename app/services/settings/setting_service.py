# app/services/settings_service.py
from sqlalchemy.orm import Session
from app.schemas.settings.setting import *

def _one(db: Session, sql: str, params=()):
    cur = db.connection().connection.cursor()
    cur.execute(sql, params)
    row = cur.fetchone()
    cur.close(); db.commit()
    return row

# ---- Policy ----
def policy_upsert(db: Session, p: PolicyUpsertIn):
    row = _one(db, """
    DECLARE @id BIGINT,@rc VARCHAR(50),@rm NVARCHAR(255);
    EXEC dbo.PRC_POLICY_UPSERT
      @p_policy_id=?,@p_policy_type=?,@p_version_no=?,@p_title=?,@p_summary_txt=?,@p_content_url=?,@p_content_md=?,
      @p_effective_dt=?,@p_is_active=?,@p_out_id=@id OUTPUT,@p_result_code=@rc OUTPUT,@p_result_msg=@rm OUTPUT;
    SELECT @id,@rc,@rm;
    """, (p.policy_id,p.policy_type,p.version_no,p.title,p.summary_txt,p.content_url,p.content_md,p.effective_dt,1 if p.is_active else 0))
    return row[0], row[1], row[2]

def policy_get(db: Session, policy_id: int):
    cur = db.connection().connection.cursor()
    cur.execute("""
    DECLARE @rc VARCHAR(50),@rm NVARCHAR(255);
    EXEC dbo.PRC_POLICY_GET @p_policy_id=?,@p_result_code=@rc OUTPUT,@p_result_msg=@rm OUTPUT;
    """,(policy_id,))
    cols = [d[0] for d in cur.description] if cur.description else []
    row = cur.fetchone()
    data = dict(zip(cols,row)) if row else None
    while cur.nextset(): pass
    cur.close(); db.commit()
    return data

def policy_list(db: Session, policy_type: str|None, only_active: bool, page: int, page_size: int):
    cur = db.connection().connection.cursor()
    cur.execute("""
    DECLARE @total INT,@rc VARCHAR(50),@rm NVARCHAR(255);
    EXEC dbo.PRC_POLICY_LIST @p_policy_type=?,@p_only_active=?,@p_page=?,@p_page_size=?,
      @p_total_count=@total OUTPUT,@p_result_code=@rc OUTPUT,@p_result_msg=@rm OUTPUT;
    SELECT @total,@rc,@rm;
    """,(policy_type,1 if only_active else 0,page,page_size))
    cols = [d[0] for d in cur.description] if cur.description else []
    rows = [dict(zip(cols,r)) for r in cur.fetchall()]
    while cur.nextset():
        if cur.description:
            total, rc, rm = cur.fetchone()
            break
    cur.close(); db.commit()
    return rows, int(total), rc, rm

# ---- Consent ----
def user_policy_consent_set(db:Session, user_id:int, p:PolicyConsentSetIn):
    row = _one(db, """
    DECLARE @rc VARCHAR(50),@rm NVARCHAR(255);
    EXEC dbo.PRC_USER_POLICY_CONSENT_SET
      @p_user_id=?,@p_policy_id=?,@p_consent_yn=?,@p_source=?,@p_sign_ip=?,
      @p_result_code=@rc OUTPUT,@p_result_msg=@rm OUTPUT;
    SELECT @rc,@rm;
    """,(user_id,p.policy_id,1 if p.consent_yn else 0,p.source,p.sign_ip))
    return row[0], row[1]

def user_policy_consent_status(db:Session, user_id:int, policy_type:str):
    cur = db.connection().connection.cursor()
    cur.execute("""
    DECLARE @rc VARCHAR(50),@rm NVARCHAR(255);
    EXEC dbo.PRC_USER_POLICY_CONSENT_STATUS
      @p_user_id=?,@p_policy_type=?,@p_result_code=@rc OUTPUT,@p_result_msg=@rm OUTPUT;
    """,(user_id,policy_type))
    cols = [d[0] for d in cur.description] if cur.description else []
    row = cur.fetchone()
    data = dict(zip(cols,row)) if row else None
    while cur.nextset(): pass
    cur.close(); db.commit()
    return data

def mkt_optin_set(db:Session, user_id:int, p:MktOptInSetIn):
    row = _one(db, """
    DECLARE @rc VARCHAR(50),@rm NVARCHAR(255);
    EXEC dbo.PRC_MKT_OPTIN_SET @p_user_id=?,@p_channel=?,@p_allow=?,@p_reason=?,@p_result_code=@rc OUTPUT,@p_result_msg=@rm OUTPUT;
    SELECT @rc,@rm;
    """,(user_id,p.channel,1 if p.allow else 0,p.reason))
    return row[0], row[1]

# ---- Third party ----
def tp_upsert(db:Session, p:TPUpsertIn):
    row = _one(db, """
    DECLARE @id INT,@rc VARCHAR(50),@rm NVARCHAR(255);
    EXEC dbo.PRC_TP_UPSERT @p_tp_id=?,@p_name=?,@p_purpose=?,@p_items=?,@p_retention=?,@p_is_active=?,
      @p_out_id=@id OUTPUT,@p_result_code=@rc OUTPUT,@p_result_msg=@rm OUTPUT;
    SELECT @id,@rc,@rm;
    """,(p.tp_id,p.name,p.purpose,p.items,p.retention,1 if p.is_active else 0))
    return row[0], row[1], row[2]

def user_tp_consent_set(db:Session, user_id:int, p:TPConsentSetIn):
    row = _one(db, """
    DECLARE @rc VARCHAR(50),@rm NVARCHAR(255);
    EXEC dbo.PRC_USER_TP_CONSENT_SET @p_user_id=?,@p_tp_id=?,@p_consent_yn=?,@p_source=?,@p_result_code=@rc OUTPUT,@p_result_msg=@rm OUTPUT;
    SELECT @rc,@rm;
    """,(user_id,p.tp_id,1 if p.consent_yn else 0,p.source))
    return row[0], row[1]

# ---- Notification ----
def noti_pref_set(db:Session, user_id:int, p:NotiPrefSetIn):
    row = _one(db, """
    DECLARE @rc VARCHAR(50),@rm NVARCHAR(255);
    EXEC dbo.PRC_NOTI_PREF_SET @p_user_id=?,@p_ch_code=?,@p_enabled=?,@p_quiet_start=?,@p_quiet_end=?,
      @p_result_code=@rc OUTPUT,@p_result_msg=@rm OUTPUT;
    SELECT @rc,@rm;
    """,(user_id,p.ch_code,1 if p.enabled else 0,p.quiet_start,p.quiet_end))
    return row[0], row[1]

def push_token_register(db:Session, user_id:int, p:PushTokenRegisterIn):
    row = _one(db, """
    DECLARE @rc VARCHAR(50),@rm NVARCHAR(255);
    EXEC dbo.PRC_PUSH_TOKEN_REGISTER @p_user_id=?,@p_provider=?,@p_device_id=?,@p_token=?,
      @p_result_code=@rc OUTPUT,@p_result_msg=@rm OUTPUT;
    SELECT @rc,@rm;
    """,(user_id,p.provider,p.device_id,p.token))
    return row[0], row[1]

def push_token_unregister(db:Session, token:str):
    row = _one(db, """
    DECLARE @rc VARCHAR(50),@rm NVARCHAR(255);
    EXEC dbo.PRC_PUSH_TOKEN_UNREGISTER @p_token=?,@p_result_code=@rc OUTPUT,@p_result_msg=@rm OUTPUT;
    SELECT @rc,@rm;
    """,(token,))
    return row[0], row[1]
