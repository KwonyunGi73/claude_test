# Data Quality Validator — 테스트 케이스 문서

- **작성자**: 권윤기
- **작성일**: 2026-06-26
- **대상 모듈**: `validators/` (null_checker, format_checker, range_checker, validity_checker, ref_integrity)
- **총 TC 수**: 29개
- **테스트 결과**: 29 PASS / 0 FAIL

---

## TC 목록

### NULL 검사 (TC-001 ~ TC-005)

| TC_ID | 테스트명 | 입력값 | 예상결과 | 결과 |
|-------|----------|--------|----------|------|
| TC-001 | 필수 컬럼 NULL 값 탐지 | `name = None` | ERROR 1건 / type=NULL | ✅ PASS |
| TC-002 | 필수 컬럼 빈 문자열 탐지 | `name = ''` | ERROR 1건 | ✅ PASS |
| TC-003 | 다중 필수 컬럼 동시 검사 | `name=''`, `email=None` | ERROR 2건 | ✅ PASS |
| TC-004 | 정상 데이터 이슈 없음 확인 | 모든 필수 컬럼 유효값 | 이슈 0건 | ✅ PASS |
| TC-005 | 존재하지 않는 컬럼명 무시 | required_cols에 없는 컬럼명 포함 | 이슈 0건 (에러 없이 통과) | ✅ PASS |

---

### 형식 검사 — 이메일 (TC-006 ~ TC-009)

| TC_ID | 테스트명 | 입력값 | 예상결과 | 결과 |
|-------|----------|--------|----------|------|
| TC-006 | @ 없는 이메일 탐지 | `'invalid-email'` | ERROR 1건 / type=FORMAT | ✅ PASS |
| TC-007 | 이중 @ 이메일 탐지 | `'bad@@email..com'` | ERROR 1건 | ✅ PASS |
| TC-008 | 정상 이메일 통과 | `'hong@example.com'` | 이슈 0건 | ✅ PASS |
| TC-009 | 빈 이메일 값 검사 건너뜀 | `''` 또는 `None` | 이슈 0건 (NULL 검사 아님) | ✅ PASS |

---

### 형식 검사 — 전화번호 (TC-010 ~ TC-011)

| TC_ID | 테스트명 | 입력값 | 예상결과 | 결과 |
|-------|----------|--------|----------|------|
| TC-010 | 하이픈 없는 전화번호 탐지 | `'01056789012'` | ERROR 1건 | ✅ PASS |
| TC-011 | 정상 전화번호 형식 통과 | `'010-1234-5678'` | 이슈 0건 | ✅ PASS |

> 허용 형식: `010-XXXX-XXXX`

---

### 형식 검사 — 날짜 (TC-012 ~ TC-015)

| TC_ID | 테스트명 | 입력값 | 예상결과 | 결과 |
|-------|----------|--------|----------|------|
| TC-012 | 존재하지 않는 월(13월) 탐지 | `'2026-13-45'` | ERROR 1건 | ✅ PASS |
| TC-013 | YYYY-MM-DD 외 형식 탐지 | `'26/01/15'` | ERROR 1건 | ✅ PASS |
| TC-014 | 미래 생년월일 탐지 | `'2030-01-01'` / `allow_future=False` | ERROR 1건 | ✅ PASS |
| TC-015 | 미래 날짜 허용 옵션 동작 확인 | `'2099-12-31'` / `allow_future=True`(기본값) | 이슈 0건 | ✅ PASS |

> TC-014 vs TC-015: `allow_future` 파라미터로 생년월일/생성일 검증 분리

---

### 범위 검사 (TC-016 ~ TC-019)

| TC_ID | 테스트명 | 입력값 | 예상결과 | 결과 |
|-------|----------|--------|----------|------|
| TC-016 | 음수 가격 ERROR 탐지 | `price = -5000` | ERROR 1건 / severity=ERROR | ✅ PASS |
| TC-017 | 최대값 초과 가격 WARNING 탐지 | `price = 12,000,000` (max=10,000,000) | WARNING 1건 / severity=WARNING | ✅ PASS |
| TC-018 | 음수 재고 탐지 | `stock = -10` | ERROR 1건 | ✅ PASS |
| TC-019 | 정상 범위 내 값 통과 | `price = 39,000 / 59,000 / 79,000` | 이슈 0건 | ✅ PASS |

> 음수는 ERROR, 범위 초과는 WARNING — 심각도 구분 설계

---

### 유효값 검사 (TC-020 ~ TC-023)

| TC_ID | 테스트명 | 입력값 | 예상결과 | 결과 |
|-------|----------|--------|----------|------|
| TC-020 | 대소문자 불일치 status 탐지 | `'ACTIVE'` (허용값: `'active'`) | ERROR 1건 / value='ACTIVE' | ✅ PASS |
| TC-021 | 허용값 외 gender 탐지 | `'X'` (허용값: M, F, N) | ERROR 1건 | ✅ PASS |
| TC-022 | 허용값 외 grade 탐지 | `'platinum'` (허용값: bronze/silver/gold/vip) | ERROR 1건 | ✅ PASS |
| TC-023 | 전체 허용값 정상 통과 | `bronze / silver / gold / vip` | 이슈 0건 | ✅ PASS |

---

### 참조 무결성 (TC-024 ~ TC-029)

| TC_ID | 테스트명 | 입력값 | 예상결과 | 결과 |
|-------|----------|--------|----------|------|
| TC-024 | 중복 ID 탐지 | `id = [1,2,7,7,3]` (7 중복) | WARNING 2건 (중복 행 모두 표시) | ✅ PASS |
| TC-025 | 중복 없는 ID 통과 | `id = [1,2,3]` | 이슈 0건 | ✅ PASS |
| TC-026 | 외래키 참조 대상 없음 탐지 | `orders.user_id = 9999` (users에 없음) | ERROR 1건 / value='9999' | ✅ PASS |
| TC-027 | 유효한 외래키 통과 | `orders.user_id = 1001, 1002` (users에 존재) | 이슈 0건 | ✅ PASS |
| TC-028 | 배송 완료일이 주문일보다 이전인 경우 탐지 | `order_date=2026-06-08`, `delivery_date=2026-06-05` | ERROR 1건 | ✅ PASS |
| TC-029 | 배송일 미기입 시 검사 건너뜀 | `delivery_date = ''` (미배송 상태) | 이슈 0건 | ✅ PASS |

---

## 실행 방법

```bash
# 의존성 설치
pip install -r requirements.txt

# QA 검사 실행
python run_qa.py

# 자동화 테스트 실행
python -m pytest tests/ -v
```

## 테스트 실행 결과

```
29 passed in 0.58s
```
