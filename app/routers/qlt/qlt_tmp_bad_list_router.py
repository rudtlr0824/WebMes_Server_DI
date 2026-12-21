from decimal import Decimal

from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    Query,
)
from sqlalchemy.orm import Session

from app.core.dependencies import get_current_user
from app.db.session import get_db

from app.schemas.qlt.qlt_tmp_bad_list_schema import (
    QltTmpBadListResponse,
)
from app.services.qlt.qlt_tmp_bad_list_service import (
    QltTmpBadListService,
)


router = APIRouter(
    prefix="/qlt/tmp",
    tags=["QLT - 수입검사"],
)


@router.get(
    "/bad/list",
    response_model=QltTmpBadListResponse,
    summary="수입검사 불량유형 목록 조회",
    description="검사번호, 순번, 구분을 기준으로 수입검사 불량유형 목록을 조회합니다.",
)
def get_qlt_tmp_bad_list(
    insp_no: str = Query(
        ...,
        alias="inspNo",
        description="검사번호",
    ),
    insp_seq: Decimal = Query(
        ...,
        alias="inspSeq",
        description="검사순번",
    ),
    gbn: str = Query(
        ...,
        alias="gbn",
        min_length=1,
        max_length=1,
        description="구분",
    ),
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
) -> QltTmpBadListResponse:
    """
    수입검사 불량유형 목록 조회
    """

    try:
        return QltTmpBadListService.get_list(
            db=db,
            chnl_cd=current_user["chnlCd"],
            insp_no=insp_no,
            insp_seq=insp_seq,
            gbn=gbn,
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
                "수입검사 불량유형 목록 조회 중 오류가 발생했습니다. "
                f"{str(exc)}"
            ),
        ) from exc
