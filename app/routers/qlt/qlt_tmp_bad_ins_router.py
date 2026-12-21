from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
)
from sqlalchemy.orm import Session

from app.core.dependencies import get_current_user
from app.db.session import get_db

from app.schemas.qlt.qlt_tmp_bad_ins_schema import (
    QltTmpBadInsRequest,
    QltTmpBadInsResponse,
)
from app.services.qlt.qlt_tmp_bad_ins_service import (
    QltTmpBadInsService,
)


router = APIRouter(
    prefix="/qlt/tmp",
    tags=["QLT - 수입검사"],
)


@router.post(
    "/bad",
    response_model=QltTmpBadInsResponse,
    summary="수입검사 불량유형 추가",
    description="검사번호와 순번을 기준으로 수입검사 불량유형을 추가합니다.",
)
def insert_qlt_tmp_bad(
    req: QltTmpBadInsRequest,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
) -> QltTmpBadInsResponse:
    """
    수입검사 불량유형 추가
    """

    try:
        return QltTmpBadInsService.insert(
            db=db,
            chnl_cd=current_user["chnlCd"],
            usr_id=current_user["usrId"],
            req=req,
        )

    except KeyError as exc:
        raise HTTPException(
            status_code=401,
            detail=(
                "로그인 정보에서 채널코드 또는 사용자 ID를 "
                "확인할 수 없습니다. 다시 로그인해 주세요."
            ),
        ) from exc

    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    except Exception as exc:
        raise HTTPException(
            status_code=500,
            detail=(
                "수입검사 불량유형 추가 중 오류가 발생했습니다. "
                f"{str(exc)}"
            ),
        ) from exc
