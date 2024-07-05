from pathlib import Path
import sys

import pandas as pd
import plotly.express as px
import streamlit as st

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.analysis import analyze_dataframe  # noqa: E402
from src.config import DatabaseConfig  # noqa: E402
from src.database import get_connection  # noqa: E402


st.set_page_config(page_title="Data Quality Dashboard", layout="wide")
st.title("Data Quality Dashboard")
st.caption("Profile an uploaded CSV or inspect historical SQL Server results.")


def query_dataframe(connection, query: str) -> pd.DataFrame:
    cursor = connection.cursor()
    cursor.execute(query)
    columns = [column[0] for column in cursor.description]
    return pd.DataFrame.from_records(
        [tuple(row) for row in cursor.fetchall()], columns=columns
    )


def show_analysis(df: pd.DataFrame, dataset_name: str) -> None:
    try:
        result = analyze_dataframe(df)
    except ValueError as exc:
        st.error(str(exc))
        return

    metrics = result["metrics"]
    columns = st.columns(6)
    values = [
        ("Overall Score", f"{result['overall_score']:.2f}"),
        ("Total Records", f"{len(df):,}"),
        ("Total Issues", f"{result['total_issues']:,}"),
        ("Completeness", f"{metrics['completeness']:.2f}%"),
        ("Validity", f"{metrics['validity']:.2f}%"),
        ("Uniqueness", f"{metrics['uniqueness']:.2f}%"),
    ]
    for column, (label, value) in zip(columns, values):
        column.metric(label, value)

    issue_frame = pd.DataFrame(result["issues"])
    missing = issue_frame.query("issue_type == 'missing_value' and issue_count > 0")
    nonzero = issue_frame.query("issue_count > 0")
    left, right = st.columns(2)
    with left:
        st.subheader("Missing values by column")
        if missing.empty:
            st.info("No missing values detected.")
        else:
            st.plotly_chart(px.bar(missing, x="column_name", y="issue_count"), use_container_width=True)
    with right:
        st.subheader("Issue types")
        grouped = nonzero.groupby("issue_type", as_index=False)["issue_count"].sum()
        if grouped.empty:
            st.info("No issues detected.")
        else:
            st.plotly_chart(px.bar(grouped, x="issue_type", y="issue_count"), use_container_width=True)

    st.subheader("Most problematic columns")
    by_column = nonzero.groupby("column_name", as_index=False)["issue_count"].sum().sort_values("issue_count", ascending=False)
    if by_column.empty:
        st.info("No problematic columns detected.")
    else:
        st.plotly_chart(px.bar(by_column, x="column_name", y="issue_count"), use_container_width=True)
    with st.expander(f"Issue details — {dataset_name}"):
        st.dataframe(nonzero, use_container_width=True, hide_index=True)


def load_database_data() -> dict[str, pd.DataFrame]:
    config = DatabaseConfig.from_env()
    history_query = """
        SELECT dataset_id, dataset_name, run_id, completed_at,
               current_score, previous_score, score_difference
        FROM dbo.vw_quality_score_trend
        ORDER BY dataset_name, completed_at, run_id
    """
    latest_query = """
        SELECT dataset_id, dataset_name, row_count, column_count, run_id,
               completed_at, overall_score, total_issues
        FROM dbo.vw_latest_dataset_quality
        WHERE run_id IS NOT NULL
    """
    metric_query = """
        SELECT latest.dataset_name, qm.metric_name, qm.metric_value
        FROM dbo.vw_latest_dataset_quality AS latest
        INNER JOIN dbo.quality_metrics AS qm ON latest.run_id = qm.run_id
    """
    issue_query = """
        SELECT latest.dataset_name, di.column_name, di.issue_type, di.issue_count
        FROM dbo.vw_latest_dataset_quality AS latest
        INNER JOIN dbo.detected_issues AS di ON latest.run_id = di.run_id
    """
    with get_connection(config) as connection:
        return {
            "history": query_dataframe(connection, history_query),
            "latest": query_dataframe(connection, latest_query),
            "metrics": query_dataframe(connection, metric_query),
            "issues": query_dataframe(connection, issue_query),
        }


tab_upload, tab_history = st.tabs(["Analyze CSV", "SQL Server History"])
with tab_upload:
    uploaded = st.file_uploader("Choose a CSV file", type=["csv"])
    if uploaded is not None:
        try:
            uploaded_df = pd.read_csv(uploaded)
            show_analysis(uploaded_df, uploaded.name)
        except (pd.errors.ParserError, UnicodeDecodeError) as exc:
            st.error(f"CSV file could not be read: {exc}")
    else:
        st.info("Upload a CSV file to calculate its profile and quality score in memory.")

with tab_history:
    if st.button("Load history from SQL Server"):
        try:
            st.session_state["database_data"] = load_database_data()
        except Exception as exc:
            st.error(f"Could not load SQL Server history: {exc}")
    database_data = st.session_state.get("database_data")
    if database_data is not None:
        history = database_data["history"]
        if history.empty:
            st.info("No completed analyses are stored yet.")
        else:
            selected = st.selectbox("Dataset", sorted(history["dataset_name"].unique()))
            filtered = history[history["dataset_name"] == selected]
            latest = database_data["latest"].query("dataset_name == @selected").iloc[0]
            metrics = database_data["metrics"].query("dataset_name == @selected")
            metric_values = dict(zip(metrics["metric_name"], metrics["metric_value"]))
            issues = database_data["issues"].query("dataset_name == @selected")

            summary_columns = st.columns(6)
            summary = [
                ("Overall Score", f"{latest['overall_score']:.2f}"),
                ("Total Records", f"{int(latest['row_count']):,}"),
                ("Total Issues", f"{int(latest['total_issues']):,}"),
                ("Completeness", f"{metric_values.get('completeness', 0):.2f}%"),
                ("Validity", f"{metric_values.get('validity', 0):.2f}%"),
                ("Uniqueness", f"{metric_values.get('uniqueness', 0):.2f}%"),
            ]
            for column, (label, value) in zip(summary_columns, summary):
                column.metric(label, value)

            st.subheader("Quality score history")
            st.plotly_chart(
                px.line(filtered, x="completed_at", y="current_score", markers=True, range_y=[0, 100]),
                use_container_width=True,
            )
            left, right = st.columns(2)
            with left:
                st.subheader("Latest issue types")
                by_type = issues.groupby("issue_type", as_index=False)["issue_count"].sum()
                st.plotly_chart(px.bar(by_type, x="issue_type", y="issue_count"), use_container_width=True)
            with right:
                st.subheader("Latest problematic columns")
                by_column = issues.groupby("column_name", as_index=False)["issue_count"].sum()
                st.plotly_chart(px.bar(by_column, x="column_name", y="issue_count"), use_container_width=True)
            st.dataframe(filtered.sort_values("completed_at", ascending=False), use_container_width=True, hide_index=True)
