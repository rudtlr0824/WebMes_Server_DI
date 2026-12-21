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

from app.schemas.qlt.qlt_etc_insp_list_schema import (
    QltEtcInspListResponse,
)
from app.services.qlt.qlt_etc_insp_list_service import (
    QltEtcInspListService,
)


router = APIRouter(
    prefix="/qlt/etc-insp",
    tags=["QLT - 기타작업검사"],
)


@router.get(
    "/list",
    response_model=QltEtcInspListResponse,
    summary="기타작업검사 목록 조회",
    description="조회기간 기준으로 기타지시 LOT 분할 건의 검사 대상 목록을 조회합니다.",
)
def get_qlt_etc_insp_list(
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
    insp_flg: str | None = Query(
        None,
        alias="insp_flg",
        description="판정 (미입력 시 전체)",
    ),
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
) -> QltEtcInspListResponse:
    """
    기타작업검사 목록 조회
    """

    try:
        return QltEtcInspListService.get_list(
            db=db,
            chnl_cd=current_user["chnlCd"],
            fm_dt=fm_dt,
            to_dt=to_dt,
            insp_flg=insp_flg,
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
                "기타작업검사 목록 조회 중 오류가 발생했습니다. "
                f"{str(exc)}"
            ),
        ) from exc
