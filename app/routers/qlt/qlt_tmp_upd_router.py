from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
)
from sqlalchemy.orm import Session

from app.core.dependencies import get_current_user
from app.db.session import get_db

from app.schemas.qlt.qlt_tmp_upd_schema import (
    QltTmpUpdRequest,
    QltTmpUpdResponse,
)
from app.services.qlt.qlt_tmp_upd_service import (
    QltTmpUpdService,
)


router = APIRouter(
    prefix="/qlt/tmp",
    tags=["QLT - 수입검사"],
)


@router.put(
    "",
    response_model=QltTmpUpdResponse,
    summary="수입검사 품질검사 결과 수정",
    description=(
        "가입고번호와 순번을 기준으로 규격/도막두께/검사결과 등 "
        "수입검사 품질검사 결과를 수정합니다."
    ),
)
def update_qlt_tmp(
    req: QltTmpUpdRequest,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
) -> QltTmpUpdResponse:
    """
    수입검사 품질검사 결과 수정
    """

    try:
        return QltTmpUpdService.update(
            db=db,
            chnl_cd=current_user["chnlCd"],
            req=req,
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
                "수입검사 품질검사 결과 수정 중 오류가 발생했습니다. "
                f"{str(exc)}"
            ),
        ) from exc
