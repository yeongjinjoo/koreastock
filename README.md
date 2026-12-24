# KoreaStock | SQL 기반 거래 데이터 검증과 예외 탐지

**Python · SQL(SQLite) · 데이터 정합성 검증 · 업무 규칙 자동화 · 회귀 테스트**

모의 거래 보고서의 승인 금액이 원장과 1원 차이 나면 어떻게 찾을 수 있을까요? [주문 처리](demo.py)와 [사후 검증](ks_manager.py)을 분리했습니다. 검증 모듈은 원장을 읽기 전용으로 열고 수량과 단가에서 승인 금액을 다시 계산합니다.

[모의 주문 데모](https://yeongjinjoo.github.io/koreastock/) · [검증 시나리오](tests/test_flow.py) · [시세 차트](alpha_desk/StockChart.jsx)

## 경영지원·IT 기획 | 업무 규정을 시스템 요건으로 바꾸기

한도를 초과한 요청은 승인 전에 막고, 이미 기록된 금액의 오류는 보고 전에 찾도록 검사 시점을 나눴습니다. 아래는 [모의 화면](https://yeongjinjoo.github.io/koreastock/)과 [흐름 테스트](tests/test_flow.py)로 점검하는 인수 기준입니다.

| 업무 요건 | 테스트 입력 | 기대 결과 |
|---|---|---|
| 종목별 예산 한도 준수 | 예산 30만 원, 5등분, 요청 61,800원 | 60,000원 한도 초과로 차단 |
| 재진입 제한 기간 준수 | 2등분으로 한도를 확보하고 경과일만 19일에서 20일로 변경 | 19일 차단, 20일 승인 |
| 보고 금액 검증 | 승인액 61,800원과 보고액 61,801원 | 차이 1원을 검출하고 원장은 그대로 유지 |

**구현 범위** — 초기 Alpha Desk에서 React와 FastAPI로 투자 성향 입력과 Gemini 상담을 실험했습니다. 현재 공개한 산출물은 React 차트, Python·SQLite 검증 모듈과 GitHub Pages 모의 화면입니다. 초기 FastAPI 서버는 공개 배포 범위에서 제외했습니다.

## 데이터 대사와 예외 탐지

| 원천 테이블 | 확인할 내용 | 탐지할 수 있는 문제 |
|---|---|---|
| `plan` | 예산, 분할 수, 보고 금액 | 승인 합계와 보고 금액의 차이 |
| `decisions` | 승인 여부, 수량, 가격, 경과일 | 한도 초과 또는 20일 이전 재진입 승인 |
| `quotes` | 관측 순서상 최초·최종 가격 | 판단 시점만 비교할 때 가려지는 가격 변화 |

다음 쿼리는 단일 계획 데모에서 금액 검사를 SQL로 재현합니다. 차이가 양수이면 보고 금액이 승인 합계보다 큽니다. Python 감사 모듈은 각 승인 시점의 누적 한도도 따로 검사합니다.

```sql
WITH ledger AS (
  SELECT COALESCE(SUM(qty * price), 0) AS spent
  FROM decisions WHERE approved = 1
)
SELECT claimed, spent, claimed - spent AS difference
FROM plan CROSS JOIN ledger;
```

## 1분 실험

1. 시작 금액 30만 원, 분산형 5등분, 3주로 시작합니다. 종목 한도는 6만 원이고 요청액은 61,800원이어서 거절됩니다.
2. 집중형 2등분으로 바꾸면 같은 신호가 통과합니다. 경과일을 20에서 19로 줄이면 재진입 규칙이 다시 차단합니다.
3. 보고 금액에 1원 오차를 넣고 사후 검사가 왜 필요한지 확인합니다.

이 화면의 배분 비율과 시세는 실험용입니다. 실계좌 연결, 투자 권유, 실주문, 외부 AI 호출은 없습니다.

## 세 프로젝트를 연결한 이유

| 단계 | 원래 다루던 문제 | 공개판에 남긴 기능 |
|---|---|---|
| Alpha Desk | 사용자가 투자 계획을 입력하고 근거를 이해할 수 있는가 | 시작 금액과 목표, 집중·분산 선택, 시세 차트, 판단 근거 문답 |
| KoreaStock | AI가 낸 후보가 규칙을 어기면 어떻게 차단할 것인가 | 지정가 단위, 종목 한도, 손절 이후 재진입 제한 |
| KS Manager | 거래 프로그램이 만든 보고서를 어떻게 검증할 것인가 | 별도 모듈이 SQLite 기록을 읽기 전용으로 열고 승인액과 가격 변화를 독립 계산 |

초기 Alpha Desk에서는 React와 FastAPI로 가입, 투자 성향 입력, 포트폴리오, 가격 차트, Gemini 상담과 자동 손절 감시를 실험했습니다. 이어 KStock AutoTrader와 KoreaStock에서 한국투자증권 API, 시세·뉴스·공시 수집, 규칙과 AI 판단을 결합했습니다. 두 버전의 주문 방식이 달라 공개 데모에서는 시세와 신호를 고정하고 의사결정 과정만 재현했습니다. 화면의 문답은 규칙 기반입니다.

### Alpha Desk에서 가져온 화면 구성 요소

[StockChart](alpha_desk/StockChart.jsx)는 초기 화면에서 시세 차트만 분리한 React 19와 Recharts 3용 컴포넌트입니다. 시세를 입력받아 첫 관측일과 현재가를 비교합니다. 기간이 달라져도 설명이 맞도록 고정된 30일 문구를 바꿨습니다. 가상 입력 예시는 다음과 같습니다.

~~~jsx
<StockChart data={{
  stock_code: "SAMPLE", current_price: 20600, price_label: "모의 시세",
  daily: [{date: "20260105", close: 19900}, {date: "20260106", close: 20600}]
}} />
~~~

설치 없이 열 수 있는 웹 데모에서는 같은 계산을 SVG와 JavaScript로 구현했습니다.

## 검증하면서 바꾼 점

매매 이력을 별도 프로그램으로 복기하다 손절 직후 같은 종목에 다시 진입한 사례를 확인했습니다. 이후 재매수 대기 규칙을 구현하고 경계일 전후를 테스트했습니다. 이 변경으로 수익이 개선됐는지는 검증하지 않았습니다.

또한 하루에 한 번만 판단한 종목은 판단 시점의 첫 가격과 마지막 가격이 같습니다. 이 두 값만 보면 그날 변화가 항상 0%로 보입니다. 그래서 독립 감사에서는 판단 시점과 별도로 수집한 시세를 사용했습니다. 데모의 관측 가격 변화율은 투자 수익률이 아닙니다.

## 로컬에서 확인하기

Python 3.11 이상에서 저장소 루트를 기준으로 실행합니다. 데모는 표준 라이브러리만 사용합니다.

```bash
python demo.py --slots 5 --qty 3
python demo.py --slots 2 --qty 3 --elapsed 19
python demo.py --slots 2 --qty 3 --elapsed 20 --mismatch
python -m pip install pytest
python -m pytest -q
```

[거래 단위 처리](app/utils/ticks.py)와 [금액 변환](app/utils/money.py)은 기존 구현에서 선별했습니다. [흐름 테스트](tests/test_flow.py)는 승인·차단, 오차 탐지, 데이터베이스 보존을 확인합니다. Python 예제는 단일 종목의 한 건을 다루며, 브라우저는 같은 예시를 별도 JavaScript로 시연합니다.

---

[전체 포트폴리오](https://github.com/yeongjinjoo)
