from __future__ import annotations

import argparse
import time
from pathlib import Path

import pandas as pd
import requests
from bs4 import BeautifulSoup


BASE_URL = "http://board.nyan101.com"
PROJECT_ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = PROJECT_ROOT / "data"


def parse_post(session: requests.Session, post_id: int) -> dict[str, object]:
    response = session.get(f"{BASE_URL}/post/{post_id}", timeout=15)
    response.raise_for_status()
    soup = BeautifulSoup(response.text, "html.parser")

    title_node = soup.select_one(".post-title")
    author_node = soup.select_one(".post-author-info span")
    content_node = soup.select_one(".post-content")

    author_text = author_node.get_text(" ", strip=True) if author_node else ""
    author_name = author_text.removeprefix("작성자:").strip()

    return {
        "post_id": post_id,
        "author_name": author_name,
        "title": title_node.get_text(" ", strip=True) if title_node else "",
        "content": content_node.get_text(" ", strip=True) if content_node else "",
        # 게시글 페이지에는 실제 작성 시각이 공개되어 있지 않다.
        "raw_time": None,
    }


def parse_comments(session: requests.Session, post_id: int) -> list[dict[str, object]]:
    response = session.get(f"{BASE_URL}/comments/{post_id}", timeout=15)
    response.raise_for_status()
    rows = response.json()

    return [
        {
            "post_id": post_id,
            "author_id": row.get("author_id"),
            "author_name": row.get("author_name", ""),
            "content": row.get("content", ""),
            "raw_time": row.get("created_at"),
        }
        for row in rows
    ]


def main() -> None:
    parser = argparse.ArgumentParser(description="nyan101 게시판 데이터 수집")
    parser.add_argument("--posts", type=int, default=100, help="수집할 게시글 수")
    parser.add_argument("--delay", type=float, default=0.15, help="요청 간 대기 시간(초)")
    args = parser.parse_args()

    DATA_DIR.mkdir(parents=True, exist_ok=True)
    session = requests.Session()
    session.headers.update(
        {"User-Agent": "WHS4-board-analysis/1.0 (educational, read-only)"}
    )

    posts: list[dict[str, object]] = []
    comments: list[dict[str, object]] = []
    failures: list[dict[str, object]] = []

    for post_id in range(1, args.posts + 1):
        try:
            posts.append(parse_post(session, post_id))
            comments.extend(parse_comments(session, post_id))
            print(f"[{post_id:03d}/{args.posts:03d}] 수집 완료")
        except (requests.RequestException, ValueError) as exc:
            failures.append({"post_id": post_id, "error": str(exc)})
            print(f"[{post_id:03d}/{args.posts:03d}] 실패: {exc}")
        time.sleep(args.delay)

    posts_df = pd.DataFrame(posts)
    comments_df = pd.DataFrame(comments)
    failures_df = pd.DataFrame(failures)

    posts_df.to_csv(DATA_DIR / "posts.csv", index=False, encoding="utf-8-sig")
    comments_df.to_csv(DATA_DIR / "comments.csv", index=False, encoding="utf-8-sig")
    failures_df.to_csv(DATA_DIR / "failures.csv", index=False, encoding="utf-8-sig")

    post_events = posts_df.assign(event_type="post", author_id=pd.NA)
    comment_events = comments_df.assign(event_type="comment")
    columns = [
        "event_type",
        "post_id",
        "author_id",
        "author_name",
        "content",
        "raw_time",
    ]
    activity_df = pd.concat(
        [post_events.reindex(columns=columns), comment_events.reindex(columns=columns)],
        ignore_index=True,
    )
    activity_df.to_csv(DATA_DIR / "activity.csv", index=False, encoding="utf-8-sig")

    print()
    print(f"게시글: {len(posts_df)}개")
    print(f"댓글: {len(comments_df)}개")
    print(f"실패: {len(failures_df)}개")
    print(f"저장 위치: {DATA_DIR}")


if __name__ == "__main__":
    main()
