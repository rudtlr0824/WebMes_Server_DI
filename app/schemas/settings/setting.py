# app/schemas/settings.py
from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime, time

# ---- Policy ----
class PolicyUpsertIn(BaseModel):
    policy_id: Optional[int] = None
    policy_type: str = Field(..., pattern="^(TERMS|PRIVACY|MARKETING|PURCHASE|THIRD_PARTY)$")
    version_no: str
    title: str
    summary_txt: Optional[str] = None
    content_url: Optional[str] = None
    content_md: Optional[str] = None
    effective_dt: Optional[datetime] = None
    is_active: bool = True

class PolicyOut(BaseModel):
    policy_id: int
    policy_type: str
    version_no: str
    title: str
    summary_txt: Optional[str] = None
    content_url: Optional[str] = None
    content_md: Optional[str] = None
    effective_dt: Optional[datetime] = None
    is_active: bool
    created_at: datetime
    updated_at: datetime

class ListResult(BaseModel):
    total: int
    items: List[dict]
    result_code: str
    result_msg: str

class SimpleResult(BaseModel):
    result_code: str
    result_msg: str

# ---- Consent ----
class PolicyConsentSetIn(BaseModel):
    policy_id: int
    consent_yn: bool
    source: Optional[str] = "APP"
    sign_ip: Optional[str] = None

class MktOptInSetIn(BaseModel):
    channel: str = Field(..., pattern="^(PUSH|SMS|EMAIL)$")
    allow: bool
    reason: Optional[str] = None

class TPUpsertIn(BaseModel):
    tp_id: Optional[int] = None
    name: str
    purpose: Optional[str] = None
    items: Optional[str] = None
    retention: Optional[str] = None
    is_active: bool = True

class TPConsentSetIn(BaseModel):
    tp_id: int
    consent_yn: bool
    source: Optional[str] = "APP"

# ---- Notification ----
class NotiPrefSetIn(BaseModel):
    ch_code: str = Field(..., pattern="^(PUSH|SMS|EMAIL|INAPP)$")
    enabled: bool
    quiet_start: Optional[time] = None
    quiet_end: Optional[time] = None

class PushTokenRegisterIn(BaseModel):
    provider: str = Field(..., pattern="^(FCM|APNS)$")
    device_id: Optional[str] = None
    token: str
