from __future__ import annotations

import os
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]
os.environ.setdefault("MPLCONFIGDIR", str(PROJECT_ROOT / ".matplotlib"))
os.environ.setdefault("MPLBACKEND", "Agg")

import matplotlib.pyplot as plt
from matplotlib import font_manager
import pandas as pd
import seaborn as sns


DATA_DIR = PROJECT_ROOT / "data"
FIGURE_DIR = PROJECT_ROOT / "figures"


def configure_plot() -> None:
    sns.set_theme(style="whitegrid")
    font_path = "/System/Library/Fonts/AppleSDGothicNeo.ttc"
    font_manager.fontManager.addfont(font_path)
    korean_font = font_manager.FontProperties(fname=font_path).get_name()
    plt.rcParams["font.family"] = korean_font
    plt.rcParams["axes.unicode_minus"] = False


def main() -> None:
    source = DATA_DIR / "comments.csv"
    if not source.exists():
        raise SystemExit("data/comments.csv가 없습니다. collect.py를 먼저 실행하세요.")

    df = pd.read_csv(source)
    if df.empty:
        raise SystemExit("수집된 댓글이 없습니다.")

    # 원본 시간대를 UTC로 가정한 분석이다. 보고서에 이 가정을 명시한다.
    df["utc_time"] = pd.to_datetime(df["raw_time"], errors="coerce", utc=True)
    df["kst_time"] = df["utc_time"].dt.tz_convert("Asia/Seoul")
    df["hour_kst"] = df["kst_time"].dt.hour
    df["weekday_kst"] = df["kst_time"].dt.dayofweek
    df["user_key"] = df["author_name"].astype(str) + " (" + df["author_id"].astype(str) + ")"
    df.to_csv(DATA_DIR / "comments_analyzed.csv", index=False, encoding="utf-8-sig")

    FIGURE_DIR.mkdir(parents=True, exist_ok=True)
    configure_plot()

    hourly = pd.crosstab(df["user_key"], df["hour_kst"]).reindex(columns=range(24), fill_value=0)
    hourly = hourly.loc[hourly.sum(axis=1).sort_values(ascending=False).index]

    height = max(8, len(hourly) * 0.28)
    plt.figure(figsize=(16, height))
    sns.heatmap(hourly, cmap="YlOrRd", linewidths=0.2)
    plt.title("사용자별 시간대 활동량 (KST, 원본 UTC 가정)")
    plt.xlabel("시간 (KST)")
    plt.ylabel("사용자")
    plt.tight_layout()
    plt.savefig(FIGURE_DIR / "activity_heatmap_count.png", dpi=220)
    plt.close()

    normalized = hourly.div(hourly.sum(axis=1).replace(0, pd.NA), axis=0).fillna(0)
    plt.figure(figsize=(16, height))
    sns.heatmap(normalized, cmap="Blues", linewidths=0.2, vmin=0)
    plt.title("사용자별 시간대 활동 비율 (KST, 행 기준 정규화)")
    plt.xlabel("시간 (KST)")
    plt.ylabel("사용자")
    plt.tight_layout()
    plt.savefig(FIGURE_DIR / "activity_heatmap_ratio.png", dpi=220)
    plt.close()

    summary = df.groupby(["author_id", "author_name"], dropna=False).agg(
        activity_count=("post_id", "size"),
        first_activity=("kst_time", "min"),
        last_activity=("kst_time", "max"),
        active_hours=("hour_kst", "nunique"),
        night_count=("hour_kst", lambda s: ((s >= 0) & (s < 6)).sum()),
    )
    summary["night_ratio"] = summary["night_count"] / summary["activity_count"]
    summary = summary.sort_values("activity_count", ascending=False).reset_index()
    summary.to_csv(DATA_DIR / "user_summary.csv", index=False, encoding="utf-8-sig")

    print(f"분석 댓글: {len(df)}개")
    print(f"사용자: {len(summary)}명")
    print(f"차트 저장 위치: {FIGURE_DIR}")
    print(f"사용자 요약: {DATA_DIR / 'user_summary.csv'}")


if __name__ == "__main__":
    main()
