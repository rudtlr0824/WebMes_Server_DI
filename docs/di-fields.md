# 대일전자 MES 입력 항목 및 조회 열 검토표

2·3차 회의록에서 요청한 부서별 화면 검토에 사용한다. 항목은 현재 구현 기준이며 최종 확정값은 아니다.
공통 항목은 회사코드, 내부 ID, 버전, 최초 등록자, 최근 수정자, 최근 수정 시각이다. 참조 열에는 선택한 자료의 회사별 내부 ID를 저장한다.

## 입력 화면

### 품목마스터관리

전용 테이블 `TB_DI_PARTS`

회사 안에서 중복될 수 없는 조합은 품목코드이다.

여기서 품목을 먼저 등록하세요. 제품등록관리와 원판·부자재·스페어에서 용도에 맞는 품목을 선택할 수 있습니다.

| 입력 항목 | 필수 | 선택 항목 또는 기준 | DB 열 | SQL 형식 |
| --- | --- | --- | --- | --- |
| 품목코드 | 필수 | 자유 입력 | `code` | NVARCHAR(80) |
| 품목명 | 필수 | 자유 입력 | `name` | NVARCHAR(80) |
| 규격 | 선택 | 자유 입력 | `spec` | NVARCHAR(80) |
| 단위 | 필수 | 자유 입력 | `unit` | NVARCHAR(80) |
| 용도 | 필수 | 제품 / 자재 / 공용 | `kind` | NVARCHAR(40) |
| 비고 | 선택 | 자유 입력 | `memo` | NVARCHAR(500) |

### 거래처관리

전용 테이블 `TB_DI_PARTNERS`

회사 안에서 중복될 수 없는 조합은 거래처 코드이다.

고객사는 제품과 사급 원판, 공급사는 발주서에서 선택합니다.

| 입력 항목 | 필수 | 선택 항목 또는 기준 | DB 열 | SQL 형식 |
| --- | --- | --- | --- | --- |
| 거래처 코드 | 필수 | 자유 입력 | `code` | NVARCHAR(80) |
| 거래처명 | 필수 | 자유 입력 | `name` | NVARCHAR(80) |
| 구분 | 필수 | 고객사 / 공급사 / 공용 | `kind` | NVARCHAR(40) |
| 비고 | 선택 | 자유 입력 | `memo` | NVARCHAR(500) |

### 공장설비 유틸리티 보유현황

전용 테이블 `TB_DI_UTILITIES`

회사 안에서 중복될 수 없는 조합은 코드이다.

| 입력 항목 | 필수 | 선택 항목 또는 기준 | DB 열 | SQL 형식 |
| --- | --- | --- | --- | --- |
| 코드 | 필수 | 자유 입력 | `code` | NVARCHAR(80) |
| 명칭 | 필수 | 자유 입력 | `name` | NVARCHAR(80) |
| 공장 / 위치 | 필수 | 자유 입력 | `plant` | NVARCHAR(80) |
| 용량 / 규격 | 필수 | 자유 입력 | `capacity` | NVARCHAR(80) |
| 보유 대수 | 필수 | 양의 정수 | `qty` | INTEGER |
| 설치일 | 선택 | YYYY-MM-DD | `installed` | DATE |
| 담당자 | 필수 | 자유 입력 | `owner` | NVARCHAR(80) |
| 상태 | 필수 | 사용 / 점검 / 중지 | `state` | NVARCHAR(40) |
| 비고 | 선택 | 자유 입력 | `memo` | NVARCHAR(500) |

### 설비·알람 기준

전용 테이블 `TB_DI_MACHINES`

회사 안에서 중복될 수 없는 조합은 코드이다.

CSV 일괄 등록을 지원한다.

반복 횟수와 시간은 설비별로 정합니다. 수집하지 않는 센서의 상한은 비워 둡니다.

| 입력 항목 | 필수 | 선택 항목 또는 기준 | DB 열 | SQL 형식 |
| --- | --- | --- | --- | --- |
| 코드 | 필수 | 자유 입력 | `code` | NVARCHAR(80) |
| 명칭 | 필수 | 자유 입력 | `name` | NVARCHAR(80) |
| 공정 | 필수 | 스택 / CNC / UV / CO₂ | `stage` | NVARCHAR(40) |
| 라인 | 필수 | 자유 입력 | `line` | NVARCHAR(80) |
| 반복 알람 횟수 | 필수 | 양의 정수 | `threshold` | INTEGER |
| 감시 구간 (분) | 필수 | 양의 정수 | `window` | INTEGER |
| 온도 상한 (℃) | 선택 | 음수 허용 | `temp` | NUMERIC(19, 6) |
| 진동 상한 (mm/s) | 선택 | 양수 | `vibration` | NUMERIC(19, 6) |
| 비고 | 선택 | 자유 입력 | `memo` | NVARCHAR(500) |

### 제품등록관리

전용 테이블 `TB_DI_PRODUCTS`

회사 안에서 중복될 수 없는 조합은 코드이다.

CSV 일괄 등록을 지원한다.

품목과 고객사를 선택하세요. 신규 품목은 품목마스터관리에서 등록합니다. 제품 행을 선택하면 아래에서 툴과 설비별 생산능력을 관리할 수 있습니다.

| 입력 항목 | 필수 | 선택 항목 또는 기준 | DB 열 | SQL 형식 |
| --- | --- | --- | --- | --- |
| 코드 | 필수 | 자유 입력 | `code` | NVARCHAR(80) |
| 명칭 | 필수 | 자유 입력 | `name` | NVARCHAR(80) |
| 고객사 코드 | 필수 | 자유 입력 | `customer` | NVARCHAR(80) |
| KPI 분류 | 필수 | 기타 / B1 / B2 / Laser CO₂ | `series` | NVARCHAR(40) |
| 장당 면적 (㎡) | 필수 | 양수 | `area` | NUMERIC(19, 6) |
| 규격 | 선택 | 자유 입력 | `spec` | NVARCHAR(80) |
| 비고 | 선택 | 자유 입력 | `memo` | NVARCHAR(500) |

### 제품별 툴 정보

전용 테이블 `TB_DI_TOOLS`

회사 안에서 중복될 수 없는 조합은 제품 + 툴 번호 + 레이어이다.

CSV 일괄 등록을 지원한다.

제품 안에서 툴 번호와 레이어를 함께 구분합니다.

| 입력 항목 | 필수 | 선택 항목 또는 기준 | DB 열 | SQL 형식 |
| --- | --- | --- | --- | --- |
| 제품 | 필수 | 제품등록관리 | `product` | NVARCHAR(36) |
| 툴 번호 | 필수 | 자유 입력 | `tool_no` | NVARCHAR(80) |
| 레이어 | 필수 | 자유 입력 | `layer` | NVARCHAR(80) |
| 주경 (mm) | 필수 | 양수 | `diameter` | NUMERIC(19, 6) |
| 장당 홀 수 | 필수 | 양의 정수 | `holes` | INTEGER |
| 비고 | 선택 | 자유 입력 | `memo` | NVARCHAR(500) |

### 제품별 설비 생산능력

전용 테이블 `TB_DI_CAPACITY`

회사 안에서 중복될 수 없는 조합은 제품 + 설비이다.

CSV 일괄 등록을 지원한다.

| 입력 항목 | 필수 | 선택 항목 또는 기준 | DB 열 | SQL 형식 |
| --- | --- | --- | --- | --- |
| 제품 | 필수 | 제품등록관리 | `product` | NVARCHAR(36) |
| 설비 | 필수 | 설비·알람 기준 | `machine` | NVARCHAR(36) |
| 시간당 처리량 (장) | 필수 | 양수 | `speed` | NUMERIC(19, 6) |
| 비고 | 선택 | 자유 입력 | `memo` | NVARCHAR(500) |

### 고객사별 홀 단가등록

전용 테이블 `TB_DI_RATES`

CSV 일괄 등록을 지원한다.

고객사는 제품 기준입니다. 해당 기간에 툴별 단가가 있으면 기본 단가보다 우선 적용합니다.

| 입력 항목 | 필수 | 선택 항목 또는 기준 | DB 열 | SQL 형식 |
| --- | --- | --- | --- | --- |
| 제품 | 필수 | 제품등록관리 | `product` | NVARCHAR(36) |
| 툴 / 레이어별 예외 | 선택 | 제품별 툴 정보 | `tool` | NVARCHAR(36) |
| 가공 구분 | 필수 | CNC / UV / CO₂ | `process` | NVARCHAR(40) |
| 적용 시작일 | 필수 | YYYY-MM-DD | `start` | DATE |
| 적용 종료일 | 선택 | YYYY-MM-DD | `end` | DATE |
| 홀 단가 (원) | 필수 | 양수 | `rate` | NUMERIC(19, 6) |
| 비고 | 선택 | 자유 입력 | `memo` | NVARCHAR(500) |

### 수주등록(대일) 마스터

전용 테이블 `TB_DI_SALES_HEADERS`

회사 안에서 중복될 수 없는 조합은 수주번호이다.

| 입력 항목 | 필수 | 선택 항목 또는 기준 | DB 열 | SQL 형식 |
| --- | --- | --- | --- | --- |
| 수주번호 | 필수 | 서버 자동 발급 | `code` | NVARCHAR(80) |
| 고객사 코드 | 필수 | 자유 입력 | `customer` | NVARCHAR(80) |
| 수주 접수일 | 필수 | YYYY-MM-DD | `day` | DATE |
| 납기일 | 필수 | YYYY-MM-DD | `due` | DATE |
| 담당자 | 필수 | 자유 입력 | `owner` | NVARCHAR(80) |
| 비고 | 선택 | 자유 입력 | `memo` | NVARCHAR(500) |

### 수주 상세

전용 테이블 `TB_DI_SALES_LINES`

회사 안에서 중복될 수 없는 조합은 수주번호 + 수주 순번이다.

| 입력 항목 | 필수 | 선택 항목 또는 기준 | DB 열 | SQL 형식 |
| --- | --- | --- | --- | --- |
| 수주번호 | 필수 | 수주등록(대일) 마스터 | `header` | NVARCHAR(36) |
| 수주 순번 | 필수 | 행별 자동 부여 | `seq` | INTEGER |
| 제품 | 필수 | 제품등록관리 | `product` | NVARCHAR(36) |
| 수주 수량 (장) | 필수 | 양의 정수 | `qty` | INTEGER |
| 납기일 | 필수 | YYYY-MM-DD | `due` | DATE |
| 비고 | 선택 | 자유 입력 | `memo` | NVARCHAR(500) |

### 작업지시등록(주문)

전용 테이블 `TB_DI_ORDERS`

회사 안에서 중복될 수 없는 조합은 LOT 번호이다.

추가에서 수주번호와 상세 행을 선택하세요. 미지시 잔량 안에서 LOT를 나누어 발행하고 실적등록으로 바로 진행합니다.

| 입력 항목 | 필수 | 선택 항목 또는 기준 | DB 열 | SQL 형식 |
| --- | --- | --- | --- | --- |
| LOT 번호 | 필수 | 생략 시 자동 발급 | `lot_no` | NVARCHAR(80) |
| 수주번호 | 필수 | 수주에서 선택, 독립 생산계획은 빈 값 | `order_no` | NVARCHAR(80) |
| 수주 순번 | 선택 | 선택한 상세의 순번 | `order_line` | INTEGER |
| 제품 | 필수 | 제품등록관리 | `product` | NVARCHAR(36) |
| 툴 번호 / 레이어 | 필수 | 제품별 툴 정보 | `tool` | NVARCHAR(36) |
| 수주 접수일 | 필수 | YYYY-MM-DD | `received` | DATE |
| 납기일 | 필수 | YYYY-MM-DD | `due` | DATE |
| 지시 수량 (장) | 필수 | 양의 정수 | `qty` | INTEGER |
| 작업 경로 | 필수 | CNC / UV / CO₂ / CNC → UV / CNC → CO₂ | `route` | NVARCHAR(40) |
| 담당자 | 필수 | 자유 입력 | `owner` | NVARCHAR(80) |
| 비고 | 선택 | 자유 입력 | `memo` | NVARCHAR(500) |

### 이전 설비 배정 이력

전용 테이블 `TB_DI_PLANS`

회사 안에서 중복될 수 없는 조합은 LOT / 수주 + 계획일 + 설비이다.

변경 전 자료 보존용입니다. 생산계획은 수주번호가 없는 독립 작업지시로 저장됩니다.

| 입력 항목 | 필수 | 선택 항목 또는 기준 | DB 열 | SQL 형식 |
| --- | --- | --- | --- | --- |
| LOT / 수주 | 필수 | 작업지시등록(주문) | `lot` | NVARCHAR(36) |
| 계획일 | 필수 | YYYY-MM-DD | `day` | DATE |
| 설비 | 필수 | 설비·알람 기준 | `machine` | NVARCHAR(36) |
| 배정 수량 | 필수 | 양의 정수 | `qty` | INTEGER |
| 담당자 | 필수 | 자유 입력 | `owner` | NVARCHAR(80) |
| 비고 | 선택 | 자유 입력 | `memo` | NVARCHAR(500) |

### PCB공정관리

전용 테이블 `TB_DI_PCB`

회사 안에서 중복될 수 없는 조합은 제품 + 공정이다.

표준 순서는 작업 참고용입니다. 앞 공정의 실적 입력이 늦어도 뒤 공정을 등록할 수 있습니다.

| 입력 항목 | 필수 | 선택 항목 또는 기준 | DB 열 | SQL 형식 |
| --- | --- | --- | --- | --- |
| 제품 | 필수 | 제품등록관리 | `product` | NVARCHAR(36) |
| 공정 | 필수 | 스택 / CNC / UV / CO₂ | `stage` | NVARCHAR(40) |
| 공정 순서 | 필수 | 양의 정수 | `sequence` | INTEGER |
| 작업 기준 | 필수 | 자유 입력 | `spec` | NVARCHAR(80) |
| 주의사항 | 선택 | 자유 입력 | `caution` | NVARCHAR(500) |
| 비고 | 선택 | 자유 입력 | `memo` | NVARCHAR(500) |

### 실적등록

전용 테이블 `TB_DI_RUNS`

주문 또는 생산계획에서 발행한 LOT를 선택하세요. 종료 시각을 비우면 작업 중입니다. 종료가 시작보다 이르면 익일 종료입니다. 작업완료 매출은 별도 등록합니다.

| 입력 항목 | 필수 | 선택 항목 또는 기준 | DB 열 | SQL 형식 |
| --- | --- | --- | --- | --- |
| LOT / 수주 | 필수 | 작업지시등록(주문) | `lot` | NVARCHAR(36) |
| 설비 | 필수 | 설비·알람 기준 | `machine` | NVARCHAR(36) |
| 작업일 | 필수 | YYYY-MM-DD | `day` | DATE |
| 시작 시각 | 필수 | HH:mm | `start_time` | NVARCHAR(5) |
| 종료 시각 | 선택 | HH:mm | `end_time` | NVARCHAR(5) |
| 투입량 (장) | 필수 | 양의 정수 | `qty` | INTEGER |
| 불량 수량 | 필수 | 0 이상 정수 | `defect` | INTEGER |
| 담당자 | 필수 | 자유 입력 | `owner` | NVARCHAR(80) |
| 비고 | 선택 | 자유 입력 | `memo` | NVARCHAR(500) |

### 작업완료 매출

전용 테이블 `TB_DI_COMPLETIONS`

완료일의 단가와 장당 홀 수를 보존합니다. 실적 합계를 자동으로 매출 처리하지 않습니다.

| 입력 항목 | 필수 | 선택 항목 또는 기준 | DB 열 | SQL 형식 |
| --- | --- | --- | --- | --- |
| LOT / 수주 | 필수 | 작업지시등록(주문) | `lot` | NVARCHAR(36) |
| 가공 구분 | 필수 | CNC / UV / CO₂ | `process` | NVARCHAR(40) |
| 작업완료일 | 필수 | YYYY-MM-DD | `day` | DATE |
| 완료량 (장) | 필수 | 양의 정수 | `qty` | INTEGER |
| 비고 | 선택 | 자유 입력 | `memo` | NVARCHAR(500) |

서버가 별도로 기록하는 열　applied_rate · holes

### 공정검사

전용 테이블 `TB_DI_CHECKS`

| 입력 항목 | 필수 | 선택 항목 또는 기준 | DB 열 | SQL 형식 |
| --- | --- | --- | --- | --- |
| LOT / 수주 | 필수 | 작업지시등록(주문) | `lot` | NVARCHAR(36) |
| 검사일 | 필수 | YYYY-MM-DD | `day` | DATE |
| 검사 종류 | 필수 | 자주검사 / 작업검사 | `kind` | NVARCHAR(40) |
| 공정 | 필수 | 스택 / CNC / UV / CO₂ | `stage` | NVARCHAR(40) |
| 검사 수량 | 필수 | 양의 정수 | `qty` | INTEGER |
| 불량 수량 | 필수 | 0 이상 정수 | `defect` | INTEGER |
| 불량 사유 | 선택 | 자유 입력 | `reason` | NVARCHAR(500) |
| 담당자 | 필수 | 자유 입력 | `owner` | NVARCHAR(80) |
| 비고 | 선택 | 자유 입력 | `memo` | NVARCHAR(500) |

### 출하검사

전용 테이블 `TB_DI_FINALS`

LOT 전체 합격 시 완제품으로 전환합니다. 불합격은 재검사 전까지 재공입니다.

| 입력 항목 | 필수 | 선택 항목 또는 기준 | DB 열 | SQL 형식 |
| --- | --- | --- | --- | --- |
| LOT / 수주 | 필수 | 작업지시등록(주문) | `lot` | NVARCHAR(36) |
| 검사일 | 필수 | YYYY-MM-DD | `day` | DATE |
| 검사 수량 | 필수 | 양의 정수 | `qty` | INTEGER |
| 불량 수량 | 필수 | 0 이상 정수 | `defect` | INTEGER |
| 판정 | 필수 | 합격 / 불합격 | `result` | NVARCHAR(40) |
| 불량 사유 | 선택 | 자유 입력 | `reason` | NVARCHAR(500) |
| 담당자 | 필수 | 자유 입력 | `owner` | NVARCHAR(80) |
| 비고 | 선택 | 자유 입력 | `memo` | NVARCHAR(500) |

### 출하등록

전용 테이블 `TB_DI_SHIPMENTS`

회사 안에서 중복될 수 없는 조합은 출하번호이다.

수주 및 출하검사 합격이 필요합니다. 분할 출하의 납기는 최종 출하일로 계산합니다.

| 입력 항목 | 필수 | 선택 항목 또는 기준 | DB 열 | SQL 형식 |
| --- | --- | --- | --- | --- |
| LOT / 수주 | 필수 | 작업지시등록(주문) | `lot` | NVARCHAR(36) |
| 출하일 | 필수 | YYYY-MM-DD | `day` | DATE |
| 출하번호 | 필수 | 자유 입력 | `delivery` | NVARCHAR(80) |
| 출하량 (장) | 필수 | 양의 정수 | `qty` | INTEGER |
| 비고 | 선택 | 자유 입력 | `memo` | NVARCHAR(500) |

### 원판·부자재·스페어

전용 테이블 `TB_DI_ITEMS`

회사 안에서 중복될 수 없는 조합은 코드이다.

CSV 일괄 등록을 지원한다.

| 입력 항목 | 필수 | 선택 항목 또는 기준 | DB 열 | SQL 형식 |
| --- | --- | --- | --- | --- |
| 코드 | 필수 | 자유 입력 | `code` | NVARCHAR(80) |
| 명칭 | 필수 | 자유 입력 | `name` | NVARCHAR(80) |
| 자재 구분 | 필수 | 비트 / 부자재 / 원판 / 원판사급 / 스페어 / 설비 / 비품 | `kind` | NVARCHAR(40) |
| 단위 | 필수 | 자유 입력 | `unit` | NVARCHAR(80) |
| 규격 / 직경 | 선택 | 자유 입력 | `spec` | NVARCHAR(80) |
| 단가 (원) | 필수 | 0 이상 | `price` | NUMERIC(19, 6) |
| 안전 재고 | 필수 | 0 이상 정수 | `minimum` | INTEGER |
| 비고 | 선택 | 자유 입력 | `memo` | NVARCHAR(500) |

### 금액별 결재 기준

전용 테이블 `TB_DI_RULES`

회사 안에서 중복될 수 없는 조합은 시작 금액 (원)이다.

청구액 이하의 기준 중 가장 큰 금액을 적용합니다. 최소 구간은 0원부터 등록하세요.

| 입력 항목 | 필수 | 선택 항목 또는 기준 | DB 열 | SQL 형식 |
| --- | --- | --- | --- | --- |
| 시작 금액 (원) | 필수 | 0 이상 | `minimum` | NUMERIC(19, 6) |
| 승인자 ID | 필수 | 자유 입력 | `approver` | NVARCHAR(80) |
| 비고 | 선택 | 자유 입력 | `memo` | NVARCHAR(500) |

### 부자재 청구

전용 테이블 `TB_DI_REQUESTS`

회사 안에서 중복될 수 없는 조합은 청구번호이다.

| 입력 항목 | 필수 | 선택 항목 또는 기준 | DB 열 | SQL 형식 |
| --- | --- | --- | --- | --- |
| 청구번호 | 필수 | 자유 입력 | `code` | NVARCHAR(80) |
| 청구일 | 필수 | YYYY-MM-DD | `day` | DATE |
| 품목 | 필수 | 원판·부자재·스페어 | `item` | NVARCHAR(36) |
| 수량 | 필수 | 양의 정수 | `qty` | INTEGER |
| 단가 (원) | 필수 | 0 이상 | `price` | NUMERIC(19, 6) |
| 요청 부서 | 필수 | 자유 입력 | `team` | NVARCHAR(80) |
| 납기일 | 필수 | YYYY-MM-DD | `due` | DATE |
| 비고 | 선택 | 자유 입력 | `memo` | NVARCHAR(500) |

서버가 별도로 기록하는 열　approver · decision · decided_by · decided_at

### 부자재 발주서등록

전용 테이블 `TB_DI_PURCHASES`

회사 안에서 중복될 수 없는 조합은 발주번호이다.

청구 승인 후 한 건씩 발주합니다. 입고는 발주 수량 한도 안에서 여러 번 가능합니다.

| 입력 항목 | 필수 | 선택 항목 또는 기준 | DB 열 | SQL 형식 |
| --- | --- | --- | --- | --- |
| 발주번호 | 필수 | 자유 입력 | `code` | NVARCHAR(80) |
| 승인 청구 | 필수 | 부자재 청구 | `request` | NVARCHAR(36) |
| 발주일 | 필수 | YYYY-MM-DD | `day` | DATE |
| 공급사 | 필수 | 자유 입력 | `vendor` | NVARCHAR(80) |
| 납기일 | 필수 | YYYY-MM-DD | `due` | DATE |
| 비고 | 선택 | 자유 입력 | `memo` | NVARCHAR(500) |

### 수입검사

전용 테이블 `TB_DI_INCOMING`

| 입력 항목 | 필수 | 선택 항목 또는 기준 | DB 열 | SQL 형식 |
| --- | --- | --- | --- | --- |
| 발주번호 | 필수 | 부자재 발주서등록 | `purchase` | NVARCHAR(36) |
| 검사일 | 필수 | YYYY-MM-DD | `day` | DATE |
| 검사 수량 | 필수 | 양의 정수 | `qty` | INTEGER |
| 불량 수량 | 필수 | 0 이상 정수 | `defect` | INTEGER |
| 불량 사유 | 선택 | 자유 입력 | `reason` | NVARCHAR(500) |
| 담당자 | 필수 | 자유 입력 | `owner` | NVARCHAR(80) |
| 비고 | 선택 | 자유 입력 | `memo` | NVARCHAR(500) |

### 자재 수불등록

전용 테이블 `TB_DI_MOVES`

비트는 연마 중 수량을 따로 추적합니다. 원판사급은 고객사별로 관리하고 사용분 차감액만 정산합니다.

| 입력 항목 | 필수 | 선택 항목 또는 기준 | DB 열 | SQL 형식 |
| --- | --- | --- | --- | --- |
| 수불일 | 필수 | YYYY-MM-DD | `day` | DATE |
| 품목 | 필수 | 원판·부자재·스페어 | `item` | NVARCHAR(36) |
| 유형 | 필수 | 입고 / 사용 / 연마출고 / 재입고 / 폐기 / 연마폐기 | `action` | NVARCHAR(40) |
| 수량 | 필수 | 양의 정수 | `qty` | INTEGER |
| 발주번호 | 선택 | 부자재 발주서등록 | `purchase` | NVARCHAR(36) |
| 사용 LOT | 선택 | 작업지시등록(주문) | `lot` | NVARCHAR(36) |
| 사급 고객사 | 선택 | 자유 입력 | `customer` | NVARCHAR(80) |
| 사급 차감액 (원) | 선택 | 0 이상 | `deduct` | NUMERIC(19, 6) |
| 비고 | 선택 | 자유 입력 | `memo` | NVARCHAR(500) |

### 설비 로그

전용 테이블 `TB_DI_SIGNALS`

회사 안에서 중복될 수 없는 조합은 설비 + 발생일 + 발생 시각 + 이벤트이다.

CSV 일괄 등록을 지원한다.

설비 원천 로그를 확인한 뒤 입력합니다. 미수집 신호는 정상으로 간주하지 않습니다.

| 입력 항목 | 필수 | 선택 항목 또는 기준 | DB 열 | SQL 형식 |
| --- | --- | --- | --- | --- |
| 설비 | 필수 | 설비·알람 기준 | `machine` | NVARCHAR(36) |
| 발생일 | 필수 | YYYY-MM-DD | `day` | DATE |
| 발생 시각 | 필수 | HH:mm | `clock` | NVARCHAR(5) |
| 이벤트 | 필수 | 가동 / 정지 / 비트파손 / 오류 / 센서 | `event` | NVARCHAR(40) |
| 오류코드 | 선택 | 자유 입력 | `error_code` | NVARCHAR(80) |
| LOT | 선택 | 작업지시등록(주문) | `lot` | NVARCHAR(36) |
| 온도 (℃) | 선택 | 음수 허용 | `temp` | NUMERIC(19, 6) |
| 진동 (mm/s) | 선택 | 0 이상 | `vibration` | NUMERIC(19, 6) |
| 도어 | 필수 | 미수집 / 열림 / 닫힘 | `door` | NVARCHAR(40) |
| 비고 | 선택 | 자유 입력 | `memo` | NVARCHAR(500) |

### 설비목표 PM관리

전용 테이블 `TB_DI_PM`

회사 안에서 중복될 수 없는 조합은 설비 + 예방정비 항목이다.

| 입력 항목 | 필수 | 선택 항목 또는 기준 | DB 열 | SQL 형식 |
| --- | --- | --- | --- | --- |
| 설비 | 필수 | 설비·알람 기준 | `machine` | NVARCHAR(36) |
| 예방정비 항목 | 필수 | 자유 입력 | `task` | NVARCHAR(80) |
| 주기 (일) | 필수 | 양의 정수 | `cycle` | INTEGER |
| 최초 예정일 | 필수 | YYYY-MM-DD | `day` | DATE |
| 담당자 | 필수 | 자유 입력 | `owner` | NVARCHAR(80) |
| 비고 | 선택 | 자유 입력 | `memo` | NVARCHAR(500) |

### 설비 정기 점검관리

전용 테이블 `TB_DI_MAINTENANCE`

회사 안에서 중복될 수 없는 조합은 정비 계획 + 점검일이다.

| 입력 항목 | 필수 | 선택 항목 또는 기준 | DB 열 | SQL 형식 |
| --- | --- | --- | --- | --- |
| 정비 계획 | 필수 | 설비목표 PM관리 | `pm` | NVARCHAR(36) |
| 점검일 | 필수 | YYYY-MM-DD | `day` | DATE |
| 점검 결과 | 필수 | 정상 / 조치 필요 / 조치 완료 | `result` | NVARCHAR(40) |
| 담당자 | 필수 | 자유 입력 | `owner` | NVARCHAR(80) |
| 점검·조치 내용 | 필수 | 자유 입력 | `action` | NVARCHAR(500) |
| 비고 | 선택 | 자유 입력 | `memo` | NVARCHAR(500) |

### 설비 부속 교체 관리

전용 테이블 `TB_DI_REPLACEMENT`

스페어만 선택할 수 있습니다. 교체 수량은 재고에서 한 번만 차감합니다.

| 입력 항목 | 필수 | 선택 항목 또는 기준 | DB 열 | SQL 형식 |
| --- | --- | --- | --- | --- |
| 설비 | 필수 | 설비·알람 기준 | `machine` | NVARCHAR(36) |
| 교체일 | 필수 | YYYY-MM-DD | `day` | DATE |
| 품목 | 필수 | 원판·부자재·스페어 | `item` | NVARCHAR(36) |
| 수량 | 필수 | 양의 정수 | `qty` | INTEGER |
| 교체 사유 | 필수 | 자유 입력 | `reason` | NVARCHAR(500) |
| 담당자 | 필수 | 자유 입력 | `owner` | NVARCHAR(80) |
| 비고 | 선택 | 자유 입력 | `memo` | NVARCHAR(500) |

### 설비관리 개선 TF LIST

전용 테이블 `TB_DI_TF`

| 입력 항목 | 필수 | 선택 항목 또는 기준 | DB 열 | SQL 형식 |
| --- | --- | --- | --- | --- |
| 설비 | 필수 | 설비·알람 기준 | `machine` | NVARCHAR(36) |
| 개선 과제 | 필수 | 자유 입력 | `task` | NVARCHAR(80) |
| 등록일 | 필수 | YYYY-MM-DD | `day` | DATE |
| 담당자 | 필수 | 자유 입력 | `owner` | NVARCHAR(80) |
| 납기일 | 필수 | YYYY-MM-DD | `due` | DATE |
| 진행 상태 | 필수 | 접수 / 조치 중 / 완료 | `status` | NVARCHAR(40) |
| 개선 결과 | 선택 | 자유 입력 | `action` | NVARCHAR(500) |
| 비고 | 선택 | 자유 입력 | `memo` | NVARCHAR(500) |

### 계측기검교정관리

전용 테이블 `TB_DI_GAUGES`

회사 안에서 중복될 수 없는 조합은 코드 + 교정일이다.

| 입력 항목 | 필수 | 선택 항목 또는 기준 | DB 열 | SQL 형식 |
| --- | --- | --- | --- | --- |
| 코드 | 필수 | 자유 입력 | `code` | NVARCHAR(80) |
| 명칭 | 필수 | 자유 입력 | `name` | NVARCHAR(80) |
| 교정일 | 필수 | YYYY-MM-DD | `day` | DATE |
| 주기 (일) | 필수 | 양의 정수 | `cycle` | INTEGER |
| 판정 | 필수 | 합격 / 불합격 | `result` | NVARCHAR(40) |
| 성적서 번호 | 필수 | 자유 입력 | `cert` | NVARCHAR(80) |
| 담당자 | 필수 | 자유 입력 | `owner` | NVARCHAR(80) |
| 비고 | 선택 | 자유 입력 | `memo` | NVARCHAR(500) |

### 고객 불만 현황

전용 테이블 `TB_DI_COMPLAINTS`

| 입력 항목 | 필수 | 선택 항목 또는 기준 | DB 열 | SQL 형식 |
| --- | --- | --- | --- | --- |
| LOT / 수주 | 필수 | 작업지시등록(주문) | `lot` | NVARCHAR(36) |
| 접수일 | 필수 | YYYY-MM-DD | `day` | DATE |
| 유형 | 필수 | 가공 / 치수 / 외관 / 수량 / 납기 / 기타 | `kind` | NVARCHAR(40) |
| 불만 수량 | 필수 | 양의 정수 | `qty` | INTEGER |
| 클레임 금액 (원) | 필수 | 0 이상 | `cost` | NUMERIC(19, 6) |
| 접수 내용 | 필수 | 자유 입력 | `issue` | NVARCHAR(500) |
| 담당자 | 필수 | 자유 입력 | `owner` | NVARCHAR(80) |
| 진행 상태 | 필수 | 접수 / 조치 중 / 완료 | `status` | NVARCHAR(40) |
| 재발 방지 대책 | 선택 | 자유 입력 | `action` | NVARCHAR(500) |
| 비고 | 선택 | 자유 입력 | `memo` | NVARCHAR(500) |

### SPC데이터 통합

전용 테이블 `TB_DI_SAMPLES`

CSV 일괄 등록을 지원한다.

| 입력 항목 | 필수 | 선택 항목 또는 기준 | DB 열 | SQL 형식 |
| --- | --- | --- | --- | --- |
| LOT / 수주 | 필수 | 작업지시등록(주문) | `lot` | NVARCHAR(36) |
| 설비 | 필수 | 설비·알람 기준 | `machine` | NVARCHAR(36) |
| 측정일 | 필수 | YYYY-MM-DD | `day` | DATE |
| 측정 시각 | 필수 | HH:mm | `clock` | NVARCHAR(5) |
| 측정 항목 | 필수 | 자유 입력 | `feature` | NVARCHAR(80) |
| 단위 | 필수 | 자유 입력 | `unit` | NVARCHAR(80) |
| 규격 하한 | 필수 | 음수 허용 | `low` | NUMERIC(19, 6) |
| 규격 상한 | 필수 | 음수 허용 | `high` | NUMERIC(19, 6) |
| 측정값 | 필수 | 음수 허용 | `value` | NUMERIC(19, 6) |
| 비고 | 선택 | 자유 입력 | `memo` | NVARCHAR(500) |

## 조회·집계 화면

### 제품등록현황

고객사 · 품번 · 제품명 · 규격 · 장당 면적 (㎡) · 툴 번호 · 레이어 · 주경 (mm) · 장당 홀 수 · 가공 기준

조회 API　`GET /di/products?sheet=product_list`

### 일자별 매출현황

완료일 · 고객사 · 사업부 · 가공 구분 · 작업 건수 · 완료 수량 · 가공 홀 수 · 작업 매출 (원)

작업완료 등록 기준입니다. 생산실적·출고 정산·수금과 구분하며 부가세를 포함하지 않습니다.

차트 축　완료일 / 작업 매출 (원)

조회 API　`GET /di/daily?sheet=sales`

### 월별 사급 정산

귀속월 · 고객사 · 작업완료 매출 · 사급 사용 차감액 · 차감 후 금액

조회 기간의 예상 정산액입니다. 정산 원장에 전표를 생성하지 않습니다.

조회 API　`GET /di/daily?sheet=settlement`

### 생산재공현황

납기일 · LOT · 고객사 · 제품 · 가공 경로 · 지시량 · 최근 공정 · 최종 실적일 · 검사 상태

납기일 기준입니다. 출하검사 합격 전까지 재공으로 표시합니다.

조회 API　`GET /di/wip?sheet=wip`

### 납기소요일

출하월 · 완납 LOT · 평균 소요일 · 최소 일수 · 최대 일수 · 목표 (일)

완납한 LOT의 최종 출하일에서 수주 접수일을 뺀 일수입니다. 당일 출하는 0일입니다.

차트 축　출하월 / 평균 소요일

조회 API　`GET /di/lead?sheet=lead`

### 납기달성(준수율) 현황

납기일 · LOT · 고객사 · 제품 · LOT 지시량 · 출하량 · 최종 출하일 · 판정 · 지연 일수

납기일로 조회합니다. 납기가 지난 미출하 건과 완납 건을 분모로 사용합니다.

조회 API　`GET /di/order_list?sheet=delivery` · `GET /di/delivery?sheet=delivery`

### 시간당 생산량

완료월 · B1 (㎡) · B2 (㎡) · Laser CO₂ (㎡) · 생산 면적 (㎡) · 가동시간 (h) · 시간당 생산량 · 목표 (㎡/h)

주력 3개 분류의 최종 가공 양품만 집계합니다. 병렬 설비별 실제 가동시간을 더하며 작업 중인 건은 제외합니다.

차트 축　완료월 / 시간당 생산량

조회 API　`GET /di/uph?sheet=uph`

### 설비별생산현황

완료일 · 설비 · 공정 · 작업 건수 · 투입량 · 양품 · 불량 · 수율 (%) · 가동 (분) · 시간당 양품

완료된 설비 실적만 집계합니다.

차트 축　설비 / 양품

조회 API　`GET /di/eq-output?sheet=output`

### 실적현황

작업일 · LOT · 고객사 · 제품 · 공정 · 설비 · 시작 · 종료 · 투입량 · 양품 · 불량 · 가동 (분) · 작업자

조회 API　`GET /di/history?sheet=run_list`

### 부자재 발주현황

발주일 · 발주번호 · 공급사 · 납기일 · 품목 · 발주 수량 · 금액 (원) · 검사 합격 · 입고 · 미입고 · 상태

조회 API　`GET /di/sub-orders?sheet=purchase_list`

### 부속 스페어 관리

품목코드 · 품목명 · 구분 · 단위 · 사급 고객사 · 기초 · 입고 · 출고 · 기말 · 연마 중 · 안전 재고 · 상태

부속 교체 이력을 출고량에 자동 반영합니다.

조회 API　`GET /di/eq-replacement?sheet=spare` · `GET /di/eq-spare?sheet=spare`

### 원판사급 재공

품목코드 · 품목명 · 구분 · 단위 · 사급 고객사 · 기초 · 입고 · 출고 · 기말 · 연마 중 · 안전 재고 · 상태

고객사별 수량만 파악하며 재고 자산 평가에서는 분리합니다.

조회 API　`GET /di/sub-stock?sheet=supplied` · `GET /di/balance?sheet=supplied`

### 부자재재고현황

품목코드 · 품목명 · 구분 · 단위 · 사급 고객사 · 기초 · 입고 · 출고 · 기말 · 연마 중 · 안전 재고 · 상태

기간 시작 전 수불을 기초로 이월합니다. 연마 중인 비트는 가용 수량에서 제외합니다.

조회 API　`GET /di/sub-stock?sheet=stock` · `GET /di/balance?sheet=stock`

### 재고일자별원장

일자 · 품목코드 · 품목명 · 구분 · 단위 · 사급 고객사 · 기초 · 입고 · 출고 · 기말 · 연마 중 · 안전 재고 · 상태

변동이 있는 날의 기초·입고·출고·기말을 품목별로 표시합니다.

조회 API　`GET /di/stock-ledger?sheet=daily_stock`

### 자재수불장

품목코드 · 품목명 · 구분 · 단위 · 사급 고객사 · 기초 · 입고 · 출고 · 기말 · 연마 중 · 안전 재고 · 상태

기간 시작 전 수불을 기초로 이월합니다. 연마 중인 비트는 가용 수량에서 제외합니다.

조회 API　`GET /di/ledger?sheet=ledger` · `GET /di/balance?sheet=ledger`

### 부자재사용현황

일자 · 품목코드 · 품목명 · 구분 · 단위 · 사급 고객사 · 유형 · 입고 · 출고 · 가용 잔량 · 연마 중 · 연마 증감 · LOT · 발주번호 · 비고

사용·교체·폐기만 집계합니다. 연마 출고는 수불명세서에서 확인하세요.

조회 API　`GET /di/sub-use?sheet=used`

### 부자재입고현황

일자 · 품목코드 · 품목명 · 구분 · 단위 · 사급 고객사 · 유형 · 입고 · 출고 · 가용 잔량 · 연마 중 · 연마 증감 · LOT · 발주번호 · 비고

비트·부자재·스페어의 입고와 연마 후 재입고입니다.

조회 API　`GET /di/sub-in?sheet=received`

### 자재수불명세서

일자 · 품목코드 · 품목명 · 구분 · 단위 · 사급 고객사 · 유형 · 입고 · 출고 · 가용 잔량 · 연마 중 · 연마 증감 · LOT · 발주번호 · 비고

기간 시작 전 수불을 기초로 이월합니다. 연마 중인 비트는 가용 수량에서 제외합니다.

조회 API　`GET /di/statement?sheet=statement`

### 출고현황

일자 · 품목코드 · 품목명 · 구분 · 단위 · 사급 고객사 · 유형 · 입고 · 출고 · 가용 잔량 · 연마 중 · 연마 증감 · LOT · 발주번호 · 비고

자재 출고와 부속 교체 내역입니다. 제품 판매출고는 출하 내역에서 조회합니다.

조회 API　`GET /di/dispatch_list?sheet=issues`

### 입고현황

일자 · 품목코드 · 품목명 · 구분 · 단위 · 사급 고객사 · 유형 · 입고 · 출고 · 가용 잔량 · 연마 중 · 연마 증감 · LOT · 발주번호 · 비고

전용 수불의 입고·재입고 내역입니다.

조회 API　`GET /di/receive_list?sheet=receipts`

### Bit파손 트렌드관리

발생일 · 설비 · 라인 · 공정 · 파손 횟수 · 반복 경보

설비별 비트 파손 로그 기준입니다.

차트 축　발생일 / 파손 횟수

조회 API　`GET /di/q-bit?sheet=bits`

### 설비중복(중대)알람

일자 · 시각 · 설비 · 이벤트 · 오류코드 · 구간 (분) · 횟수 · 기준 · 경보 사유

같은 설비의 동일 오류코드 또는 비트 파손이 설정된 시간 안에 반복되는지 확인합니다.

조회 API　`GET /di/eq-alarm?sheet=alerts`

### 설비 감시/알림 모니터링

설비 · 설비명 · 라인 · 공정 · 가동 상태 · 최근 수신 · 온도 (℃) · 진동 (mm/s) · 도어 · 최근 이벤트 · 경보

마지막으로 등록된 로그입니다. 30초 간격으로 다시 조회합니다. 실제 수집기 연결 전의 정보는 현장 상태와 다를 수 있습니다.

조회 API　`GET /di/monitor?sheet=monitor`

### 수율/불량률

검사일 · 검사 종류 · 공정 · 검사량 · 양품 · 불량 · 수율 (%) · 불량률 (%)

수입·공정·출하검사별 검사 수량을 분모로 사용합니다. 재검사도 별도 검사로 집계합니다.

조회 API　`GET /di/q-yield?sheet=yield`

### 클레임 트렌드관리

접수월 · 고객사 · 유형 · 접수 건수 · 불만 수량 · 클레임 금액 · 미완료 · 완료율 (%)

접수월 단위 고객사별 집계입니다.

차트 축　접수월 / 접수 건수

조회 API　`GET /di/q-claim?sheet=claims`

### 공정능력관리도

제품 · 설비 · 항목 · 단위 · 하한 · 상한 · 표본 수 · 평균 · 군내 표준편차 · Cp · Cpk · 전체 표준편차 · Pp · Ppk · 규격 이탈

동일 제품·설비·항목·단위·규격별로 구분합니다. Cp·Cpk는 이동범위 기준, Pp·Ppk는 전체 표본 기준입니다. 표본 부족이나 편차 0인 경우 지수를 비웁니다.

조회 API　`GET /di/q-capability?sheet=capability` · `GET /di/q-spc?sheet=capability`

### 수주현황

접수일 · 수주번호 · 순번 · LOT · 고객사 · 제품 · 상세 수주량 · 상세 미지시 잔량 · LOT 지시량 · 출하량 · LOT 미출하량 · 진행 상태 · 툴·레이어 · 작업 경로 · 납기일

상세 수주량과 미지시 잔량은 같은 순번의 모든 LOT에 공통입니다. 합계는 수주등록(대일)에서 확인하세요. 이전 LOT는 상세 수량을 표시하지 않습니다.

조회 API　`GET /di/order_list?sheet=order_status`

### 출하 내역

출하일 · 출하번호 · LOT · 수주번호 · 고객사 · 제품 · 출하량 · 담당자

조회 API　`GET /di/dispatch_list?sheet=shipped`

### 출하검사 현황

검사일 · LOT · 제품 · 고객사 · 판정 · 검사 수량 · 불량 · 불량 사유 · 검사자

조회 API　`GET /di/inspection_list?sheet=test_history`

### 수입검사 현황

검사일 · 발주번호 · 품목 · 검사 수량 · 합격 수량 · 불량 · 불량 사유 · 검사자

조회 API　`GET /di/incoming_list?sheet=incoming_history`

### 계획생산 작업검사 현황

검사일 · LOT · 제품 · 공정 · 검사량 · 불량 · 불량 사유 · 검사자

조회 API　`GET /di/work_list?sheet=work_history`

### 자주검사 현황

검사일 · LOT · 제품 · 공정 · 검사량 · 불량 · 불량 사유 · 검사자

조회 API　`GET /di/self_list?sheet=self_history`
