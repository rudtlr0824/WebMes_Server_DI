# 수금관리 최종 디자인 API 반영 결과

작업일: 2026-10-21

## 결과와 실DB 확인 한계

기존 경로·Method·인증·응답 구조와 필드를 유지하며 입금정보, 할인율, 할인액, 채권 감소액 및 차손처리 항목을 추가했다. 할인/합계/미수잔액/상태 계산은 프로시저에 맡긴다. Python에서 계산식·JOIN·채번을 중복 구현하지 않는다. 삭제 구현은 변경하지 않았다.

작업 전 기존 DB 설정으로 timeout=5 연결 후 6개 프로시저의 sys.parameters 이름·타입·길이·precision·scale을 조회하려 했으나 연결 단계에서 SQLSTATE 08001이 발생했다. 실제 프로시저 정의와 반환 컬럼을 확인하지 못했으며 **현재 DB에 신규 변경이 반영되어 있다고 확인한 상태가 아니다.** 구현 및 Mock은 요청서 계약을 기준으로 한다. 실DB 호환성 확인 전에는 검증 완료/배포 가능으로 해석하면 안 된다. DB 불일치 여부도 미확정이다. 신규 cltBilCd 길이는 명시되지 않아 임의 최대 길이를 부여하지 않았다.

DB INSERT/UPDATE/DELETE, 프로시저·테이블 변경, 서버 배포 및 재시작은 하지 않았다.

## 변경 파일

Schema 5개:

- `app/schemas/sal/clt_bil_mst_schema.py`
- `app/schemas/sal/clt_bil_list_schema.py`
- `app/schemas/sal/clt_bil_dtl_schema.py`
- `app/schemas/sal/clt_bil_ins_schema.py`
- `app/schemas/sal/clt_bil_upd_schema.py`

Service 5개:

- `app/services/sal/clt_bil_mst_service.py`
- `app/services/sal/clt_bil_list_service.py`
- `app/services/sal/clt_bil_dtl_service.py`
- `app/services/sal/clt_bil_ins_service.py`
- `app/services/sal/clt_bil_upd_service.py`

Router 2개:

- `app/routers/sal/clt_bil_ins_router.py`: 입력 의미 설명과 0%/10%/다건/차손 Y 예시
- `app/routers/sal/clt_bil_upd_router.py`: 기존값 유지/0% 변경/입금정보 비우기/차손 Y·N 예시

기타:

- 기존 테스트 5개 수정: `tests/test_clt_bil_mst_api.py`, `tests/test_clt_bil_list_api.py`, `tests/test_clt_bil_dtl_api.py`, `tests/test_clt_bil_ins_api.py`, `tests/test_clt_bil_upd_api.py` — 추가 응답과 파라미터 수를 검증하도록 확장
- 신규 `tests/test_clt_bil_discount_api.py` — 할인/신규 입력 호환성 및 조회 매핑 검증 10개
- 신규 본 보고서

main.py, 삭제 Schema/Service/Router/테스트, 수금현황·거래명세서·출력·프론트엔드 파일은 변경하지 않았다.

## API별 변경 계약

| 기존 Method 및 경로 (유지) | 입력 변경 | 응답 추가 |
|---|---|---|
| GET /sal/clt/bil/mst/list | 없음 | cltDcAmt, settleAmt |
| GET /sal/clt/bil/list | 없음 | cltBilCd, cltDcRt, cltDcAmt, lossFlg, settleAmt, dtlDcAmt |
| GET /sal/clt/bil/detail/{cltBilNo} | 없음 | 마스터 5개·디테일 5개 (아래 표) |
| POST /sal/clt/bil/insert | cltBilCd, cltDcRt, lossFlg | cltBilCd, cltDcRt, cltDcAmt, settleAmt, lossFlg |
| PUT /sal/clt/bil/update | cltBilCd, cltDcRt, lossFlg | cltBilCd, cltDcRt, cltDcAmt, settleAmt, lossFlg |
| DELETE /sal/clt/bil/delete | 없음 | 없음 |

각 API의 Prefix, Swagger Tag 및 Summary를 유지했다. 조회는 기존 items 구조, 상세는 마스터+details 구조, 저장은 기존 최상위 결과 구조다. 기존 필드는 삭제하지 않았다. 응답 속성 수는 수주목록 13개, 수금목록 24개, 상세 최상위 21개(20개 마스터+details) 및 디테일 18개, 등록 결과 12개, 수정 결과 15개다.

### 입력과 코드 구분

- cltCd → @CLT_CD: 기존 수금방법 코드 유지
- cltBilCd → @CLT_BIL_CD: 별도 입금정보 코드
- bankAcctNm → @BANK_ACCT_NM: 입금정보 옆 계좌정보 문자열
- cltDcRt → @CLT_DC_RT: Decimal 할인율
- lossFlg → @LOSS_FLG: 차손 Y/N

등록은 cltBilCd 기본 None, 할인율 기본 Decimal(0), lossFlg 생략/null은 N이다. 할인율 null은 등록 입력으로 허용하지 않는다. 수정의 신규 세 필드는 생략/null을 모두 None으로 전달하여 DB에서 기존값을 유지하도록 한다. 명시적 cltDcRt=0과 cltBilCd=''는 그대로 전달하며 초기화와 기존값 유지를 구분한다. 수정 lossFlg=Y 또는 N은 명시적 변경이다.

할인율은 유한 Decimal, 범위 0~100, 소수 최대 3자리다. 4자리 이상은 끝자리가 0이어도 거부하며 반올림하지 않는다. lossFlg는 정확히 Y/N만 허용한다. 디테일 금액은 기존 NUMERIC(18,3), 0 초과 검증을 유지한다. 마스터 총수금액·할인액·채권 감소액 및 디테일 할인액은 요청에 허용하지 않는다. 기존 extra=forbid로 422 처리한다.

### 저장과 직렬화

기존 named EXEC 및 raw cursor `?` 바인딩에 @CLT_BIL_CD, @CLT_DC_RT, @LOSS_FLG를 추가했다. 14개 바인딩을 사용하며 날짜·영업지역·거래처·수금번호·비고·details 매핑은 유지한다. @CLT_DC_RT에는 Decimal/None을 직접 전달한다. details는 기존 model_dump(mode='json') 및 json.dumps(ensure_ascii=False)를 사용하며 Decimal 금액은 문자열로 정밀도를 보존한다. 디테일 JSON에는 계산된 할인액을 추가하지 않는다.

로그인 chnlCd와 usrId만 DB에 전달한다. Body에서 신원을 변경할 수 없으며 기존 인증과 입력·업무·시스템 예외 처리 정책을 유지한다. 성공 결과 검증 및 메시지 소비 후 commit, 실패 시 rollback·예외 전달, 자동 재시도 부재를 유지한다. DB 업무 오류의 400/기존 중복코드 409와 시스템 오류의 안전한 500도 유지된다.

## 신규 SQL 컬럼 매핑 및 의미

| 응답 위치 | SQL 컬럼 → 응답 필드 |
|---|---|
| 수주목록 | CLT_DC_AMT → cltDcAmt, SETTLE_AMT → settleAmt |
| 수금목록 | CLT_BIL_CD → cltBilCd, CLT_DC_RT → cltDcRt, CLT_DC_AMT → cltDcAmt, LOSS_FLG → lossFlg, SETTLE_AMT → settleAmt, DTL_DC_AMT → dtlDcAmt |
| 상세 마스터 | CLT_BIL_CD → cltBilCd, CLT_DC_RT → cltDcRt, MST_CLT_DC_AMT → mstCltDcAmt, LOSS_FLG → lossFlg, MST_SETTLE_AMT → mstSettleAmt |
| 상세 디테일 | CLT_DC_AMT → cltDcAmt, SETTLE_AMT → settleAmt, TOTAL_DC_AMT → totalDcAmt, OTHER_DC_AMT → otherDcAmt, TOTAL_SETTLE_AMT → totalSettleAmt |
| 등록/수정 결과 | CLT_BIL_CD → cltBilCd, CLT_DC_RT → cltDcRt, CLT_DC_AMT → cltDcAmt, SETTLE_AMT → settleAmt, LOSS_FLG → lossFlg |

할인액 컬럼(NULL/누락)은 Decimal(0)으로 반환한다. 다른 기존 NULL 정책은 유지한다. Decimal은 JSON 문자열, 날짜는 YYYY-MM-DD, 일시는 기존 ISO 8601이다. cltDcRt 및 settleAmt 등 할인액 이외의 신규 결과가 NULL/누락이면 None이며 API가 값을 추정하지 않는다. 따라서 누락된 신규 DB 컬럼의 존재 검증은 별도로 필요하다.

cltAmt/mstCltAmt는 실제 수금액이며 할인액을 더하지 않는다. 할인은 이번 실제 수금액 기준으로 DB에서 계산한다. settleAmt는 실제 수금액+할인액, rmnAmt는 수주금액에서 누적 실제 수금액·할인액을 뺀 DB 결과다. cltSt는 할인 포함 채권 감소액 기준 DB 상태를 그대로 전달한다. lossFlg는 계산에 영향을 주지 않는다.

maxEditAmt 설명은 '수주금액 - 다른 수금액 - 다른 할인액', 즉 수금액+할인액으로 정리 가능한 최대 채권금액으로 수정했다. 자기 자신의 기존 수금액과 할인액을 제외하는 계산/초과 검증, 수정 순번 유지·추가·제외·전체 합계 재계산은 기존 수정 프로시저에 맡기며 API에서 병합·계산하지 않는다. 상세의 LEFT JOIN NULL 디테일 제외 정책은 유지한다.

## Swagger 및 테스트

입력 신규 필드별 한글 설명과 cltCd/cltBilCd 구분, 실제 수금액 입력, 계산 금액을 입력하지 않는 이유, 수정의 null/0/빈 문자열 차이를 문서화했다. 등록의 0%·10%·다건·차손 Y, 수정의 10%·0%·차손 Y/N·기존값 유지·입금정보 비우기를 선택 가능한 요청 Example로 제공한다. 응답 Example에는 신규 할인정보를 추가했고 수주목록에는 500만 원=실제 수금 450만+할인 50만, 잔액 0/수금완료 예시를 제공한다. 상세 예시는 할인 포함 잔액과 기존 금액의 차이를 보여준다.

전체 자동 테스트 **141개 통과**: 이번 신규 10개, 기존 131개(요청 계약 확장에 맞춘 기존 테스트 수정 포함). 삭제, 거래명세서, 수금현황, 출고지시서 출력 등 기존 회귀 테스트도 포함된다.

신규 테스트는 기존 입력 기본값, 등록/수정의 할인율 0·10·100·소수, loss Y/N/null, 수정 null·0·빈 문자열 구분, 세 코드의 별도 바인딩, 다건 금액 직렬화, 잘못된 할인율/차손 차단, 계산 금액 입력 차단, 신규 응답 필드와 할인 NULL→0, 수금완료 예시, 상세 현재/누적/타 수금 할인 구분, 기존 DB 결과 그대로 전달, Swagger 예시의 실제 Schema 검증을 확인한다. 기존 트랜잭션 실패·커밋 실패·업무 오류·인증·영업지역·중복/빈 디테일 테스트도 통과한다.

```powershell
.\.venv\Scripts\python.exe -c "import sys,unittest; sys.path.append(r'C:\Users\rudtl\anaconda3\Lib\site-packages'); result=unittest.TextTestRunner().run(unittest.defaultTestLoader.discover('tests')); sys.exit(not result.wasSuccessful())"
```

가상환경에 없는 httpx는 기존 로컬 Anaconda 설치를 해당 테스트 프로세스에서 참조했으며 의존성/서버 환경을 변경하지 않았다.

## 미검증 및 남은 확인

실제 6개 DB 프로시저 정의·신규 파라미터 타입/길이·NULL 의미·반환 컬럼 반영 여부는 연결 실패로 미검증이다. 안전한 테스트 DB에서 sys.parameters/sys.sql_modules 및 실제 결과 메타데이터를 먼저 확인해야 한다. 불일치가 확인되면 API 계약/DB 수정안을 별도로 검토해야 하며 운영 DB를 임의 변경하지 않는다.

할인 ROUND(금회수금×할인율/100,3), 마스터 합계, 할인 포함 잔액·상태, 자기 자신 제외 한도, 동시 잠금, 기존 순번 유지, 추가·삭제, 저장 후 영구 반영, 삭제 후 수금/할인 감소와 잔액 복원, 채번 정보 보존은 DB 로직이며 Mock은 정확성을 증명하지 않는다. 실제 트랜잭션 중첩 경계와 부분 저장 없는 롤백도 미검증이다. 프로시저가 외부 트랜잭션까지 확정하는 구조라면 Python rollback이 이미 확정된 변경을 취소하지 못할 수 있다. 테스트용 격리 환경에서 확인해야 한다.

현재 완료 범위는 요청 계약에 따른 코드 수정·문서화·Mock 및 회귀 검증이며, 실제 KSTD 연동 검증은 남아 있다. 서버 배포·재시작은 수행하지 않았다.
