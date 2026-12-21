from decimal import Decimal

from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    Path,
)
from sqlalchemy.orm import Session

from app.core.dependencies import get_current_user
from app.db.session import get_db

from app.schemas.qlt.qlt_tmp_bad_del_schema import (
    QltTmpBadDeleteResponse,
)
from app.services.qlt.qlt_tmp_bad_del_service import (
    QltTmpBadDeleteService,
)


router = APIRouter(
    prefix="/qlt/tmp",
    tags=["QLT - 수입검사"],
)


@router.delete(
    "/bad/{insp_no}/{insp_seq}/{bad_cd}/{gbn}",
    response_model=QltTmpBadDeleteResponse,
    summary="수입검사 불량유형 삭제",
    description="검사번호, 순번, 불량코드, 구분을 기준으로 등록된 수입검사 불량유형을 삭제합니다.",
)
def delete_qlt_tmp_bad(
    insp_no: str = Path(
        ...,
        min_length=1,
        max_length=20,
        description="검사번호",
    ),
    insp_seq: Decimal = Path(
        ...,
        gt=0,
        description="검사순번",
    ),
    bad_cd: str = Path(
        ...,
        min_length=1,
        max_length=20,
        description="불량코드",
    ),
    gbn: str = Path(
        ...,
        min_length=1,
        max_length=1,
        description="구분",
    ),
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
) -> QltTmpBadDeleteResponse:
    """
    수입검사 불량유형 삭제
    """

    try:
        return QltTmpBadDeleteService.delete(
            db=db,
            chnl_cd=current_user["chnlCd"],
            insp_no=insp_no,
            insp_seq=insp_seq,
            bad_cd=bad_cd,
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
                "수입검사 불량유형 삭제 중 오류가 발생했습니다. "
                f"{str(exc)}"
            ),
        ) from exc
