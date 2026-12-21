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

from app.schemas.qlt.qlt_tmp_list_schema import (
    QltTmpListResponse,
)
from app.services.qlt.qlt_tmp_list_service import (
    QltTmpListService,
)


router = APIRouter(
    prefix="/qlt/tmp",
    tags=["QLT - 수입검사"],
)


@router.get(
    "/list",
    response_model=QltTmpListResponse,
    summary="수입검사 목록 조회",
    description="조회기간 및 사업장 기준으로 수입검사 대상 목록을 조회합니다.",
)
def get_qlt_tmp_list(
    area_cd: str = Query(
        ...,
        alias="areaCd",
        description="사업장코드",
    ),
    co_cd: str | None = Query(
        None,
        alias="coCd",
        description="거래처코드 (미입력 시 전체)",
    ),
    insp_flg: str | None = Query(
        None,
        alias="insp_flg",
        description="판정 (미입력 시 전체)",
    ),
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
) -> QltTmpListResponse:
    """
    수입검사 목록 조회
    """

    try:
        return QltTmpListService.get_list(
            db=db,
            chnl_cd=current_user["chnlCd"],
            area_cd=area_cd,
            co_cd=co_cd,
            insp_flg=insp_flg,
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
                "수입검사 목록 조회 중 오류가 발생했습니다. "
                f"{str(exc)}"
            ),
        ) from exc
