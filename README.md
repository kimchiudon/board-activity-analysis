# Board Activity Analysis

`board.nyan101.com`의 공개 게시글과 댓글을 수집하여 사용자별 활동 시간대를 KST로 시각화하고, SNS 커뮤니티에서 비정상적으로 보이는 활동 패턴을 분석한 프로젝트입니다.

## 주요 결과

- 게시글 100개와 댓글 2,724개를 전수 수집했습니다.
- 댓글 작성자 ID를 기준으로 사용자 25명을 식별했습니다.
- 전체 댓글의 37.7%가 KST 00:00~05:59에 작성되었습니다.
- 김준호(9670044)는 240시간 동안 매시간 17분에 정확히 댓글을 작성했습니다.
- 윤중수(7291765)는 서로 다른 70개 게시글에 같은 시각으로 기록된 댓글 70개를 작성했습니다.
- 대상 사이트는 Amazon S3 Static Website Hosting과 Route 53을 사용한 정적 구조로 추정했습니다.

## 시각화

### 사용자별 시간대 활동량

![사용자별 시간대 활동량](figures/activity_heatmap_count.png)

### 사용자별 시간대 활동 비율

![사용자별 시간대 활동 비율](figures/activity_heatmap_ratio.png)

## 실행 방법

Python 3.11 이상을 권장합니다.

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python src/collect.py
python src/analyze.py
```

실행 결과는 `data/`와 `figures/`에 생성됩니다.

## 프로젝트 구조

```text
.
├── src/
│   ├── collect.py
│   └── analyze.py
├── figures/
│   ├── activity_heatmap_count.png
│   └── activity_heatmap_ratio.png
├── report/
│   └── [WHS4기]해커의프로그래밍 - 김민철(9498).pdf
├── requirements.txt
└── README.md
```

## 분석 가정과 한계

- 댓글 시각에는 시간대 정보가 없어 원본을 UTC로 가정한 뒤 KST로 변환했습니다.
- 게시글 페이지에는 실제 게시 시각과 작성자 ID가 없어 게시글 작성 시각을 추정하여 채우지 않았습니다.
- S3 객체의 `Last-Modified`는 배포 시각일 수 있으므로 사용자 활동 시각으로 사용하지 않았습니다.
- 활동 패턴만으로 사용자를 악성 사용자 또는 봇이라고 단정하지 않습니다.
- 원본 댓글 CSV는 대량 공개를 피하고 재현 스크립트만 저장소에 포함합니다.

## 보고서

[최종 분석 보고서](<report/[WHS4기]해커의프로그래밍 - 김민철(9498).pdf>)

## 데이터 출처

- 분석 대상: [http://board.nyan101.com/](http://board.nyan101.com/)
- 수집 방식: 공개 HTML 및 `/comments/{post_id}` JSON에 대한 읽기 전용 요청

