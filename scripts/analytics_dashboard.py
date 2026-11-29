"""Streamlit + Plotly analytics dashboard & rule-based recommender for RPG Shorts Factory."""

from __future__ import annotations

import sqlite3
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DB_PATH = PROJECT_ROOT / "data" / "publish_log.db"

st.set_page_config(
    page_title="RPG Shorts Factory — Analytics",
    page_icon="📊",
    layout="wide",
)


def _duration_bucket(sec: float) -> str:
    if sec < 60:
        return "<60s"
    if sec < 90:
        return "60-90s"
    if sec < 120:
        return "90-120s"
    return "120-180s"


def _hour_window(hour: int) -> str:
    if 5 <= hour < 9:
        return "05:00-08:59"
    if 9 <= hour < 13:
        return "09:00-12:59"
    if 13 <= hour < 17:
        return "13:00-16:59"
    if 17 <= hour < 22:
        return "17:00-21:59"
    return "22:00-04:59"


@st.cache_data(ttl=30)
def load_analytics_data(db_path: Path = DB_PATH) -> tuple[pd.DataFrame, pd.DataFrame]:
    if not db_path.exists():
        return pd.DataFrame(), pd.DataFrame()

    with sqlite3.connect(str(db_path)) as conn:
        videos_df = pd.read_sql_query("SELECT * FROM videos", conn)
        snaps_df = pd.read_sql_query("SELECT * FROM metrics_snapshots", conn)

    if videos_df.empty:
        return videos_df, snaps_df

    videos_df["publish_dt"] = pd.to_datetime(videos_df["publish_timestamp"], utc=True, errors="coerce")
    videos_df["upload_hour"] = videos_df["publish_dt"].dt.hour.fillna(0).astype(int)
    videos_df["duration_bucket"] = videos_df["video_duration_sec"].astype(float).apply(_duration_bucket)
    videos_df["hour_window"] = videos_df["upload_hour"].apply(_hour_window)

    if snaps_df.empty:
        merged = videos_df.copy()
        merged["views"] = 0
        merged["likes"] = 0
        merged["comments"] = 0
        merged["engagement_rate"] = 0.0
        merged["hours_since_publish"] = 0.0
        merged["view_velocity"] = 0.0
        return merged, snaps_df

    snaps_df["fetched_dt"] = pd.to_datetime(snaps_df["fetched_at"], utc=True, errors="coerce")
    latest_snaps = (
        snaps_df.sort_values(["fetched_dt", "id"])
        .groupby("video_id", as_index=False)
        .last()
    )
    merged = videos_df.merge(
        latest_snaps[
            ["video_id", "fetched_at", "hours_since_publish", "views", "likes", "comments", "engagement_rate"]
        ],
        on="video_id",
        how="left",
    )
    merged["views"] = merged["views"].fillna(0).astype(int)
    merged["likes"] = merged["likes"].fillna(0).astype(int)
    merged["comments"] = merged["comments"].fillna(0).astype(int)
    merged["engagement_rate"] = merged["engagement_rate"].fillna(0.0).astype(float)
    merged["hours_since_publish"] = merged["hours_since_publish"].fillna(0.0).astype(float)
    merged["view_velocity"] = merged["views"] / merged["hours_since_publish"].clip(lower=0.1)
    return merged, snaps_df


def build_recommendations(df: pd.DataFrame) -> dict[str, str]:
    """Rule-based pandas aggregation recommender (zero LLM calls)."""
    if df.empty:
        return {
            "hook": "Insufficient data",
            "hook_detail": "Upload and fetch metrics for at least 1 video.",
            "duration": "90-120s",
            "duration_detail": "Default target range until snapshot data is available.",
            "window": "05:00-08:59",
            "window_detail": "Default 6:00 AM window until snapshot data is available.",
        }

    hook_agg = (
        df.groupby("hook_category", as_index=False)
        .agg(avg_views=("views", "mean"), avg_eng=("engagement_rate", "mean"), count=("video_id", "count"))
        .sort_values(["avg_views", "avg_eng"], ascending=[False, False])
    )
    top_hook = hook_agg.iloc[0]

    dur_agg = (
        df.groupby("duration_bucket", as_index=False)
        .agg(avg_velocity=("view_velocity", "mean"), avg_views=("views", "mean"), count=("video_id", "count"))
        .sort_values(["avg_velocity", "avg_views"], ascending=[False, False])
    )
    top_dur = dur_agg.iloc[0]

    win_agg = (
        df.groupby("hour_window", as_index=False)
        .agg(avg_velocity=("view_velocity", "mean"), avg_views=("views", "mean"), count=("video_id", "count"))
        .sort_values(["avg_velocity", "avg_views"], ascending=[False, False])
    )
    top_win = win_agg.iloc[0]

    return {
        "hook": str(top_hook["hook_category"]),
        "hook_detail": f"Avg {top_hook['avg_views']:,.1f} views | {top_hook['avg_eng'] * 100:.2f}% engagement ({int(top_hook['count'])} videos)",
        "duration": str(top_dur["duration_bucket"]),
        "duration_detail": f"Avg {top_dur['avg_velocity']:,.2f} views/hr ({int(top_dur['count'])} videos)",
        "window": str(top_win["hour_window"]),
        "window_detail": f"Avg {top_win['avg_velocity']:,.2f} views/hr ({int(top_win['count'])} videos)",
    }


def main() -> None:
    st.title("📊 RPG Shorts Factory — YouTube Analytics & Recommender")

    df, snaps_df = load_analytics_data()
    if df.empty:
        st.warning(
            "No video data found in `data/publish_log.db`. Run `uv run python scripts/fetch_analytics.py --seed-channel` first."
        )
        return

    # KPI Cards
    total_videos = len(df)
    total_views = int(df["views"].sum())
    avg_eng = float(df["engagement_rate"].mean() * 100)
    avg_vel = float(df["view_velocity"].mean())
    best_row = df.sort_values(["views", "engagement_rate"], ascending=False).iloc[0]

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Published Videos", total_videos)
    c2.metric("Total Views", f"{total_views:,}")
    c3.metric("Avg Engagement", f"{avg_eng:.2f}%")
    c4.metric("Avg Velocity", f"{avg_vel:,.2f} views/hr")

    st.caption(
        f"Top Performing Video: **{best_row['title_text']}** ({int(best_row['views']):,} views) | Total Snapshots: {len(snaps_df)}"
    )

    st.divider()

    # Next-Episode Recommender Panel (Pure Pandas Rules)
    st.subheader("🎯 Next-Episode Recommender (Rule-Based Aggregation)")
    rec = build_recommendations(df)
    r1, r2, r3 = st.columns(3)
    r1.info(f"**Best Hook Category**\n\n### {rec['hook']}\n{rec['hook_detail']}")
    r2.info(f"**Ideal Duration Range**\n\n### {rec['duration']}\n{rec['duration_detail']}")
    r3.info(f"**Best Upload Hour Window (UTC)**\n\n### {rec['window']}\n{rec['window_detail']}")

    st.divider()

    # Charts Row
    left, right = st.columns(2)

    with left:
        st.subheader("A/B Hook Category Comparison")
        hook_summary = (
            df.groupby("hook_category", as_index=False)
            .agg(
                avg_views=("views", "mean"),
                avg_engagement_pct=("engagement_rate", lambda s: s.mean() * 100),
                videos=("video_id", "count"),
            )
        )
        hook_melted = hook_summary.melt(
            id_vars=["hook_category", "videos"],
            value_vars=["avg_views", "avg_engagement_pct"],
            var_name="metric",
            value_name="value",
        )
        fig_hook = px.bar(
            hook_melted,
            x="hook_category",
            y="value",
            color="metric",
            barmode="group",
            hover_data=["videos"],
            labels={"hook_category": "Hook Category", "value": "Value", "metric": "Metric"},
        )
        st.plotly_chart(fig_hook, use_container_width=True)

    with right:
        st.subheader("Timing & Duration Velocity")
        fig_timing = px.scatter(
            df,
            x="upload_hour",
            y="view_velocity",
            size="video_duration_sec",
            color="hook_category",
            hover_name="title_text",
            hover_data=["episode_number", "views", "video_duration_sec", "engagement_rate"],
            labels={
                "upload_hour": "Upload Hour (UTC)",
                "view_velocity": "View Velocity (views/hr)",
                "video_duration_sec": "Duration (s)",
                "hook_category": "Hook Category",
            },
        )
        fig_timing.update_xaxes(dtick=2, range=[-0.5, 23.5])
        st.plotly_chart(fig_timing, use_container_width=True)

    st.divider()

    # Export & Data Table
    export_df = df.drop(columns=["publish_dt"], errors="ignore")
    st.download_button(
        label="⬇️ Download Joined Analytics CSV (Power BI Ready)",
        data=export_df.to_csv(index=False).encode("utf-8"),
        file_name="analytics_master.csv",
        mime="text/csv",
    )
    st.dataframe(export_df, use_container_width=True)


if __name__ == "__main__":
    main()
