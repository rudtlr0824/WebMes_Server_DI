from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
)
from sqlalchemy.orm import Session

from app.core.dependencies import get_current_user
from app.db.session import get_db

from app.schemas.inaud.inuad_dtl_ins_schema import (
    InaudDtlInsertRequest,
    InaudDtlInsertResponse,
)
from app.services.inaud.inuad_dtl_ins_service import (
    InaudDtlInsertService,
)


router = APIRouter(
    prefix="/inaud",
    tags=["INAUD_품목 입출고"],
)


@router.post(
    "/dtl/insert",
    response_model=InaudDtlInsertResponse,
    summary="품목입출고 상세 추가",
    description=(
        "선택한 수불번호에 품목, 수량, 단가, 금액, "
        "LOT 번호 등의 품목입출고 상세 데이터를 추가합니다. "
        "채널코드와 등록사용자는 로그인 정보에서 가져옵니다."
    ),
)
def insert_inaud_dtl(
    req: InaudDtlInsertRequest,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
) -> InaudDtlInsertResponse:
    """
    품목입출고 상세 추가

    로그인 정보:
        current_user["chnlCd"]
        current_user["usrId"]
    """

    try:
        return InaudDtlInsertService.insert(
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
        raise HTTPException(
            status_code=400,
            detail=str(exc),
        ) from exc

    except Exception as exc:
        raise HTTPException(
            status_code=500,
            detail=(
                "품목입출고 상세 등록 중 오류가 발생했습니다. "
                f"{str(exc)}"
            ),
        ) from exc