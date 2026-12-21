from datetime import date

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.core.dependencies import get_current_user
from app.db.session import get_db
from app.schemas.man.jb_hist_schema import JbHistResponse
from app.services.man.jb_hist_service import JbHistService


router = APIRouter(prefix="/man/jb", tags=["MAN-실적현황"])


@router.get("/history", response_model=JbHistResponse)
def get_jb_history(
    fm_dt: date = Query(
        ...,
        alias="fmDt",
        description="지시일자 조회 시작일 (YYYY-MM-DD)",
    ),
    to_dt: date = Query(
        ...,
        alias="toDt",
        description="지시일자 조회 종료일 (YYYY-MM-DD)",
    ),
    search: str | None = Query(
        default=None,
        max_length=200,
        description="작업지시번호, 품번, 품명 또는 주문번호 통합 검색어",
    ),
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
) -> JbHistResponse:
    try:
        return JbHistService.get_history(
            db=db,
            chnl_cd=current_user["chnlCd"],
            fm_dt=fm_dt,
            to_dt=to_dt,
            search=search,
        )
    except KeyError as exc:
        raise HTTPException(
            status_code=401,
            detail="로그인 정보에서 채널코드를 확인할 수 없습니다. 다시 로그인해 주세요.",
        ) from exc
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(
            status_code=500,
            detail=f"실적현황 조회 중 오류가 발생했습니다. {str(exc)}",
        ) from exc
