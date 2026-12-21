/* ============================================================
   프로시저 : dbo.SP_SAL_RTN_REG_LIST
   메뉴     : 영업관리 > 반품(등록)입고
   화면     : 하단 반품 등록 내역 그리드
   기능     : 반품등록 상세 목록 조회

   [조회조건]
   @CHNL_CD : 채널코드 (필수)
   @FM_DT   : 반품 시작일자 (선택)
   @TO_DT   : 반품 종료일자 (선택)
   @CO_NO   : 거래처코드 (선택)
   @AREA_CD : 영업지역 (선택)
   @SEARCH  : 통합검색 (선택)
   @RTN_ST  : 반품상태 (선택, NULL = 전체)

   [통합검색 대상]
   - 반품번호
   - 원출고번호
   - 수주번호
   - 거래처코드 / 거래처명
   - 품번 / 품명 / 규격

   [반품상태]
   R : 승인대기
   A : 승인완료
   C : 신청취소

   [주의]
   1. 마스터 + 상세 JOIN
   2. 반품 상세 1건당 1행
   3. 조회 전용, 재고/수불 변경 없음
   4. 날짜는 반품등록일자 RTN_DT 기준
   5. NULL 조회조건은 전체 조회
   ============================================================ */

ALTER PROCEDURE dbo.SP_SAL_RTN_REG_LIST
      @CHNL_CD VARCHAR(50)
    , @FM_DT VARCHAR(10) = NULL
    , @TO_DT VARCHAR(10) = NULL
    , @CO_NO VARCHAR(50) = NULL
    , @AREA_CD VARCHAR(20) = NULL
    , @SEARCH VARCHAR(200) = NULL
    , @RTN_ST VARCHAR(1) = NULL
    , @ORG_INSRL_NO VARCHAR(15) = NULL
    , @ORG_INSRL_SEQ NUMERIC(5,0) = NULL
AS
BEGIN
    SET NOCOUNT ON;

    /* ========================================================
       1. 조회조건 정리
       ======================================================== */
    SET @CHNL_CD = NULLIF(LTRIM(RTRIM(@CHNL_CD)), '');
    SET @FM_DT = NULLIF(LTRIM(RTRIM(@FM_DT)), '');
    SET @TO_DT = NULLIF(LTRIM(RTRIM(@TO_DT)), '');
    SET @CO_NO = NULLIF(LTRIM(RTRIM(@CO_NO)), '');
    SET @AREA_CD = NULLIF(LTRIM(RTRIM(@AREA_CD)), '');
    SET @SEARCH = NULLIF(LTRIM(RTRIM(@SEARCH)), '');
    SET @RTN_ST = NULLIF(UPPER(LTRIM(RTRIM(@RTN_ST))), '');

    DECLARE @FM_DATE DATE = TRY_CONVERT(DATE, @FM_DT, 23)
          , @TO_DATE DATE = TRY_CONVERT(DATE, @TO_DT, 23);

    /* ========================================================
       2. 입력값 검증
       ======================================================== */
    IF @CHNL_CD IS NULL
        THROW 53401, 'CHNL_CD is required.', 1;

    IF @FM_DT IS NOT NULL AND
       (@FM_DATE IS NULL OR CONVERT(VARCHAR(10), @FM_DATE, 23) <> @FM_DT)
        THROW 53402, 'Invalid FM_DT.', 1;

    IF @TO_DT IS NOT NULL AND
       (@TO_DATE IS NULL OR CONVERT(VARCHAR(10), @TO_DATE, 23) <> @TO_DT)
        THROW 53403, 'Invalid TO_DT.', 1;

    IF @FM_DATE IS NOT NULL AND @TO_DATE IS NOT NULL
       AND @FM_DATE > @TO_DATE
        THROW 53404, 'FM_DT cannot be greater than TO_DT.', 1;

    IF @RTN_ST IS NOT NULL AND @RTN_ST NOT IN ('R','A','C')
        THROW 53405, 'Invalid return status.', 1;

    /* ========================================================
       3. 반품등록 내역 조회
       - 반품상세 단위
       - 마스터 / 품목 / 거래처 / 원출고 연결
       ======================================================== */
    SELECT ROW_NUMBER() OVER
           (
               ORDER BY M.RTN_DT DESC, M.RTN_NO DESC, D.RTN_SEQ
           ) AS RN

         /* 반품 마스터 */
         , M.RTN_NO
         , D.RTN_SEQ
         , CONVERT(VARCHAR(10), M.RTN_DT, 23) AS RTN_DT
         , M.AREA_CD
         , M.CO_NO
         , C.CO_NM
         , M.RTN_USR_ID
         , M.RTN_RMK AS MAST_RTN_RMK

         /* 원출고 */
         , D.ORG_INSRL_NO
         , D.ORG_INSRL_SEQ
         , CONVERT(VARCHAR(10), OM.INAUD_DT, 23) AS ORG_INAUD_DT
         , OD.INAUD_QTY AS ORG_OUT_QTY
         , OD.LOC_CD AS ORG_LOC_CD

         /* 수주 */
         , D.SL_RLSE_NO
         , D.SL_RLSE_SEQ

         /* 품목 */
         , D.ITM_CD
         , I.ITM_NM
         , I.ITM_SZ_NM

         /* 반품 수량 / 금액 */
         , D.RTN_QTY
         , D.RTN_PRC
         , D.RTN_SUPPLY_AMT
         , D.RTN_TAX_AMT
         , D.RTN_AMT

         /* 반품 사유 */
         , D.RTN_RSN_CD
         , D.RTN_RSN
         , D.RTN_RMK

         /* 반품 처리상태 */
         , D.RTN_ST
         , CASE D.RTN_ST
               WHEN 'R' THEN N'승인대기'
               WHEN 'A' THEN N'승인완료'
               WHEN 'C' THEN N'신청취소'
           END AS RTN_ST_NM

         /* 입고승인 연결 */
         , D.RTN_LOC_CD
         , D.RTN_INAUD_NO
         , D.RTN_INAUD_SEQ
         , D.APRV_USR_ID
         , CONVERT(VARCHAR(19), D.APRV_DT, 120) AS APRV_DT

         /* 등록 / 수정정보 */
         , D.CRE_USR_ID
         , D.CRE_DT
         , D.UPD_USR_ID
         , D.UPD_DT

    FROM dbo.TB_SAL_RTN_DTL D

    INNER JOIN dbo.TB_SAL_RTN_MAST M
       ON M.CHNL_CD = D.CHNL_CD
      AND M.RTN_NO = D.RTN_NO

    LEFT JOIN dbo.TB_CD_CO C
       ON C.CHNL_CD = M.CHNL_CD
      AND C.CO_NO = M.CO_NO

    LEFT JOIN dbo.TB_CD_ITM I
       ON I.CHNL_CD = D.CHNL_CD
      AND I.ITM_CD = D.ITM_CD

    LEFT JOIN dbo.TB_INAUD_DTL OD
       ON OD.CHNL_CD = D.CHNL_CD
      AND OD.INSRL_NO = D.ORG_INSRL_NO
      AND OD.INSRL_SEQ = D.ORG_INSRL_SEQ
      AND OD.INAUD_CD = 'IGS'

    LEFT JOIN dbo.TB_INAUD_MAST OM
       ON OM.CHNL_CD = OD.CHNL_CD
      AND OM.INSRL_NO = OD.INSRL_NO

    WHERE D.CHNL_CD = @CHNL_CD
      AND (@ORG_INSRL_NO IS NULL OR D.ORG_INSRL_NO = @ORG_INSRL_NO)
      AND (@ORG_INSRL_SEQ IS NULL OR D.ORG_INSRL_SEQ = @ORG_INSRL_SEQ)

      /* 반품 등록일자 */
      AND (@FM_DATE IS NULL OR M.RTN_DT >= @FM_DATE)
      AND (@TO_DATE IS NULL OR M.RTN_DT < DATEADD(DAY, 1, @TO_DATE))

      /* 거래처 / 영업지역 */
      AND (@CO_NO IS NULL OR M.CO_NO = @CO_NO)
      AND (@AREA_CD IS NULL OR M.AREA_CD = @AREA_CD)

      /* 반품 처리상태 */
      AND (@RTN_ST IS NULL OR D.RTN_ST = @RTN_ST)

      /* 통합검색 */
      AND
      (
             @SEARCH IS NULL
          OR M.RTN_NO LIKE '%' + @SEARCH + '%'
          OR D.ORG_INSRL_NO LIKE '%' + @SEARCH + '%'
          OR D.SL_RLSE_NO LIKE '%' + @SEARCH + '%'
          OR M.CO_NO LIKE '%' + @SEARCH + '%'
          OR C.CO_NM LIKE '%' + @SEARCH + '%'
          OR D.ITM_CD LIKE '%' + @SEARCH + '%'
          OR I.ITM_NM LIKE '%' + @SEARCH + '%'
          OR I.ITM_SZ_NM LIKE '%' + @SEARCH + '%'
      )

    ORDER BY M.RTN_DT DESC, M.RTN_NO DESC, D.RTN_SEQ
    OPTION (RECOMPILE);
END;