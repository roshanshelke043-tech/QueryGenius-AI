import sqlite3
import streamlit as st
import pandas as pd
import plotly.express as px

from core.ai_engine import AIEngine


# ==========================================
# PAGE CONFIGURATION
# ==========================================

st.markdown("""
<style>

.ai-header {
    font-size: 28px;
    font-weight: 800;
    color: #00E5FF;
}

.ai-subtitle {
    color: #94A3B8;
    font-size: 13px;
    margin-bottom: 20px;
}

.ai-card {
    background: linear-gradient(145deg, #151F32, #111827);
    border: 1px solid #243247;
    border-radius: 13px;
    padding: 18px;
    margin-bottom: 15px;
}

.ai-label {
    color: #94A3B8;
    font-size: 13px;
}

.ai-value {
    color: #00E5FF;
    font-size: 23px;
    font-weight: 800;
}

div[data-testid="stChatMessage"] {
    background-color: #111827;
    border: 1px solid #243247;
    border-radius: 12px;
}

</style>
""", unsafe_allow_html=True)


# ==========================================
# AI ENGINE INITIALIZATION
# ==========================================

@st.cache_resource
def get_ai_engine():
    return AIEngine()


# ==========================================
# RESULT COLUMN DETECTION
# ==========================================

def get_result_columns(sql_query):

    ai = get_ai_engine()

    connection = sqlite3.connect(
        f"file:{ai.database_path}?mode=ro",
        uri=True
    )

    try:

        cursor = connection.cursor()
        cursor.execute(sql_query)

        return [
            description[0]
            for description in cursor.description
        ]

    finally:
        connection.close()


# ==========================================
# RESULT TABLE AND VISUALIZATION
# ==========================================

def display_results(sql_query, results, message_id):

    if not results:
        st.info("No records found for this question.")
        return

    try:

        columns = get_result_columns(sql_query)

        result_df = pd.DataFrame(
            results,
            columns=columns
        )

        st.markdown("### 📋 Query Results")

        st.caption(
            f"{len(result_df):,} records returned"
        )

        st.dataframe(
            result_df,
            width="stretch",
            hide_index=True
        )

        # CSV DOWNLOAD

        csv_data = result_df.to_csv(
            index=False
        ).encode("utf-8-sig")

        st.download_button(
            label="⬇️ Download Results CSV",
            data=csv_data,
            file_name=f"querygenius_results_{message_id}.csv",
            mime="text/csv",
            width="stretch",
            key=f"ai_download_{message_id}"
        )

        # AUTOMATIC CHART GENERATION

        numeric_columns = result_df.select_dtypes(
            include="number"
        ).columns.tolist()

        categorical_columns = result_df.select_dtypes(
            exclude="number"
        ).columns.tolist()

        if numeric_columns and categorical_columns:

            st.markdown("### 📊 Data Visualization")

            chart_col1, chart_col2 = st.columns(2)

            with chart_col1:

                x_column = st.selectbox(
                    "Select Category",
                    categorical_columns,
                    key=f"ai_chart_x_{message_id}"
                )

            with chart_col2:

                y_column = st.selectbox(
                    "Select Numeric Value",
                    numeric_columns,
                    key=f"ai_chart_y_{message_id}"
                )

            chart_type = st.selectbox(
                "Chart Type",
                [
                    "Bar Chart",
                    "Line Chart",
                    "Pie Chart"
                ],
                key=f"ai_chart_type_{message_id}"
            )

            if chart_type == "Bar Chart":

                fig = px.bar(
                    result_df,
                    x=x_column,
                    y=y_column,
                    title=f"{y_column} by {x_column}"
                )

            elif chart_type == "Line Chart":

                fig = px.line(
                    result_df,
                    x=x_column,
                    y=y_column,
                    markers=True,
                    title=f"{y_column} Trend"
                )

            else:

                fig = px.pie(
                    result_df,
                    names=x_column,
                    values=y_column,
                    hole=0.45,
                    title=f"{y_column} Distribution"
                )

            fig.update_layout(
                paper_bgcolor="#111827",
                plot_bgcolor="#111827",
                font_color="#CBD5E1",
                height=400,
                margin=dict(
                    l=20,
                    r=20,
                    t=50,
                    b=20
                )
            )

            st.plotly_chart(
                fig,
                width="stretch",
                key=f"ai_plot_{message_id}"
            )

    except Exception as error:

        st.warning(
            f"Could not display result visualization: {error}"
        )


# ==========================================
# AI RESPONSE PROCESSING
# ==========================================

def process_question(question):

    try:

        with st.spinner(
            "🤖 Gemini AI is analyzing your data..."
        ):

            ai = get_ai_engine()

            response = ai.ask(question)

            return {
                "success": True,
                "question": question,
                "sql_query": response["sql_query"],
                "results": response["results"],
                "insights": response["insights"],
                "total_records": response["total_records"]
            }

    except Exception as error:

        return {
            "success": False,
            "question": question,
            "error": str(error)
        }


# ==========================================
# RESPONSE DISPLAY
# ==========================================

def display_response(message, message_id):

    if not message["success"]:

        st.error(
            f"AI Assistant Error: {message['error']}"
        )

        return

    st.markdown("### 💡 AI Business Insights")

    st.markdown(
        message["insights"]
    )

    st.markdown("---")

    with st.expander(
        "🔍 View Generated SQL Query"
    ):

        st.code(
            message["sql_query"],
            language="sql"
        )

    display_results(
        message["sql_query"],
        message["results"],
        message_id
    )


# ==========================================
# MAIN AI ASSISTANT PAGE
# ==========================================

def render_ai_assistant():

    st.markdown(
        '<div class="ai-header">🤖 AI Data Assistant</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="ai-subtitle">'
        'Ask questions about your business data using Gemini AI.'
        '</div>',
        unsafe_allow_html=True
    )

    # SESSION STATE

    if "ai_chat_history" not in st.session_state:
        st.session_state.ai_chat_history = []

    if "ai_pending_question" not in st.session_state:
        st.session_state.ai_pending_question = None

    if "ai_message_counter" not in st.session_state:
        st.session_state.ai_message_counter = 0

    # TOP STATUS

    status_col1, status_col2 = st.columns(2)

    with status_col1:

        st.markdown("""
        <div class="ai-card">
            <div class="ai-label">AI MODEL</div>
            <div class="ai-value">Gemini AI</div>
        </div>
        """, unsafe_allow_html=True)

    with status_col2:

        st.markdown("""
        <div class="ai-card">
            <div class="ai-label">ANALYTICS ENGINE</div>
            <div class="ai-value">Dynamic SQL</div>
        </div>
        """, unsafe_allow_html=True)

    # SUGGESTED QUESTIONS

    st.markdown("### 💬 Suggested Questions")

    suggestions = [
        "What is my total revenue?",
        "Show top 5 products by revenue",
        "Which category performs best?",
        "Show monthly sales trend",
        "Which city has the highest sales?",
        "Show total orders by payment method"
    ]

    suggestion_cols = st.columns(3)

    for index, question in enumerate(suggestions):

        with suggestion_cols[index % 3]:

            if st.button(
                question,
                key=f"ai_suggestion_{index}",
                width="stretch"
            ):

                st.session_state.ai_pending_question = question

    st.markdown("---")

    # CHAT HISTORY

    st.markdown("### 💬 Conversation")

    for index, message in enumerate(
        st.session_state.ai_chat_history
    ):

        message_id = f"history_{index}"

        with st.chat_message("user"):
            st.write(message["question"])

        with st.chat_message("assistant"):

            display_response(
                message,
                message_id
            )

    # CHAT INPUT

    user_question = st.chat_input(
        "Ask anything about your sales data..."
    )

    question_to_process = (
        st.session_state.ai_pending_question
        or user_question
    )

    if question_to_process:

        st.session_state.ai_pending_question = None

        message_id = (
            f"message_{st.session_state.ai_message_counter}"
        )

        st.session_state.ai_message_counter += 1

        with st.chat_message("user"):
            st.write(question_to_process)

        with st.chat_message("assistant"):

            response = process_question(
                question_to_process
            )

            display_response(
                response,
                message_id
            )

        st.session_state.ai_chat_history.append(
            response
        )

    # CLEAR CHAT

    st.markdown("---")

    if st.session_state.ai_chat_history:

        if st.button(
            "🗑️ Clear Conversation",
            width="stretch",
            key="ai_clear_conversation"
        ):

            st.session_state.ai_chat_history = []

            st.session_state.ai_message_counter = 0

            st.rerun()