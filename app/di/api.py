"""본 서버는 기존 세션 의존성을, 로컬 시험 앱은 별도 SQLite 세션을 주입한다."""
from datetime import date
from typing import Literal
from fastapi import APIRouter, Depends, HTTPException, Query
from fastapi.encoders import jsonable_encoder
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session
from sqlalchemy.exc import SQLAlchemyError
from .service import Store, require
from .sales import SalesOrder, balances, read_sales, save_sales, issue
from .views import PAGES, View
from .imports import BULK, load_file


class Upload(BaseModel):
    content: str = Field(min_length=1, max_length=1_000_000)


class Change(BaseModel):
    action: Literal["create", "update", "delete", "approve", "reject"]
    values: dict[str, str | int | float | None] = Field(default_factory=dict, max_length=32)
    id: str | None = Field(default=None, max_length=36)
    version: int | None = Field(default=None, ge=1)


def make_router(db_provider, identity):
    router = APIRouter(prefix="/di", tags=["대일전자 전용"])

    def service(db: Session = Depends(db_provider), actor: dict = Depends(identity)):
        try:
            yield Store(db, actor["chnlCd"], actor["usrId"])
        except PermissionError as exc:
            raise HTTPException(403, str(exc)) from exc
        except ValueError as exc:
            db.rollback()
            raise HTTPException(409, str(exc)) from exc
        except SQLAlchemyError as exc:
            db.rollback()
            raise HTTPException(503, "대일전자 확장 DB 연결 또는 테이블 구성을 확인하세요.") from exc

    from .collections_api import attach
    attach(router, service)

    @router.get("/masters/hidden")
    def hidden(store: Store = Depends(service)):
        from .reference import LEGACY_SOURCES, legacy_codes
        return {k: legacy_codes(store, k) for k in LEGACY_SOURCES}

    @router.get("/sales-order")
    def sales(store: Store = Depends(service)):
        return {"rtnCd": "OK", "data": jsonable_encoder(read_sales(store))}

    @router.post("/sales-order/save")
    def save(payload: SalesOrder, store: Store = Depends(service)):
        return {"rtnCd": "OK", "data": save_sales(store, payload)}

    @router.get("/{page}")
    def read(page: str, sheet: str | None = None, start: date | None = None,
             end: date | None = None, search: str = Query("", max_length=150),
             store: Store = Depends(service)):
        require(page in PAGES, "알 수 없는 메뉴입니다.")
        require(not start or not end or start <= end, "조회 기간을 확인하세요.")
        key = sheet or PAGES[page].split()[0]
        data = View(store, start, end, search).build(page, key)
        if page == "order":
            data["headers"] = balances(store)
        data["bulk"] = key in BULK and data["editable"]
        return {"rtnCd": "OK", "data": jsonable_encoder(data)}

    @router.post("/{page}/{sheet}/batch")
    def batch(page: str, sheet: str, payload: Upload, store: Store = Depends(service)):
        require(sheet in PAGES.get(page, "").split(), "이 메뉴에서 등록할 수 없습니다.")
        return {"rtnCd": "OK", "data": {"count": load_file(store, sheet, payload.content)}}

    @router.post("/{page}/{sheet}")
    def modify(page: str, sheet: str, payload: Change, store: Store = Depends(service)):
        require(sheet in PAGES.get(page, "").split(), "이 메뉴에서 저장할 수 없습니다.")
        if payload.action in ("create", "update"):
            values = payload.values
            if sheet == "moves" and values.get("action") == "입고":
                if page == "receive" and not values.get("purchase"):
                    item = store.get("items", values.get("item"))
                    require(item["kind"] == "원판사급", "정입고는 발주번호를 선택하세요. 발주 없는 건은 품목 기타입고에서 등록하세요.")
                if page == "other-in":
                    require(not values.get("purchase"), "발주 건은 품목 정입고에서 등록하세요.")
            if sheet == "checks" and page in ("work", "check"):
                require(values.get("kind") == ("작업검사" if page == "work" else "자주검사"), "검사 종류를 확인하세요.")
        if sheet == "orders":
            uid = issue(store, page, payload)
            if payload.action != "delete":
                return {"rtnCd": "OK", "data": {"id": uid, "lot": store.get("orders", uid)["lot_no"]}}
        else:
            uid = store.change(sheet, payload.action, payload.values, payload.id, payload.version)
        return {"rtnCd": "OK", "data": {"id": uid}}

    return router
