from datetime import date

from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    Query,
)
from sqlalchemy.orm import Session

from app.core.dependencies import get_current_user
from app.db.session import get_db

from app.schemas.qlt.qlt_sl_out_insp_list_schema import (
    QltSlOutInspListResponse,
)
from app.services.qlt.qlt_sl_out_insp_list_service import (
    QltSlOutInspListService,
)


router = APIRouter(
    prefix="/qlt/sl-out-insp",
    tags=["QLT - 출하검사"],
)


@router.get(
    "/list",
    response_model=QltSlOutInspListResponse,
    summary="출하검사(출하 상세) 목록 조회",
    description="출하일자 기준으로 출하검사 목록을 조회합니다.",
)
def get_qlt_sl_out_insp_list(
    fm_dt: date = Query(
        ...,
        alias="fmDt",
        description="조회 시작일 (YYYY-MM-DD)",
    ),
    to_dt: date = Query(
        ...,
        alias="toDt",
        description="조회 종료일 (YYYY-MM-DD)",
    ),
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
) -> QltSlOutInspListResponse:
    """
    출하검사(출하 상세) 목록 조회
    """

    try:
        return QltSlOutInspListService.get_list(
            db=db,
            chnl_cd=current_user["chnlCd"],
            fm_dt=fm_dt,
            to_dt=to_dt,
        )

    except KeyError as exc:
        raise HTTPException(
            status_code=401,
            detail=(
                "로그인 정보에서 채널코드를 확인할 수 없습니다. "
                "다시 로그인해 주세요."
            ),
        ) from exc

    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    except Exception as exc:
        raise HTTPException(
            status_code=500,
            detail=(
                "출하검사 목록 조회 중 오류가 발생했습니다. "
                f"{str(exc)}"
            ),
        ) from exc
