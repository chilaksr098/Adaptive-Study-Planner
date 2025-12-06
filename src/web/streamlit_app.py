"""Streamlit web interface for Adaptive Study Planner."""

import streamlit as st
import requests
import plotly.graph_objects as go
import plotly.express as px
from datetime import datetime
from typing import Optional, Dict, Any
import yaml
from pathlib import Path


def load_config() -> dict:
    """Load configuration from config.yaml."""
    config_path = Path(__file__).parent.parent.parent / "configs" / "config.yaml"
    with open(config_path, "r") as f:
        return yaml.safe_load(f)


# Load API configuration
config = load_config()
api_config = config.get("api", {})
API_BASE_URL = f"http://{api_config.get('host', 'localhost')}:{api_config.get('port', 8000)}"


def init_session_state():
    """Initialize session state variables."""
    if "user_id" not in st.session_state:
        st.session_state.user_id = None
    if "current_item_index" not in st.session_state:
        st.session_state.current_item_index = 0
    if "queue" not in st.session_state:
        st.session_state.queue = []
    if "show_answer" not in st.session_state:
        st.session_state.show_answer = False
    if "selected_topic" not in st.session_state:
        st.session_state.selected_topic = "All Topics"
    if "clear_qa_flag" not in st.session_state:
        st.session_state.clear_qa_flag = False
    if "clear_ai_flag" not in st.session_state:
        st.session_state.clear_ai_flag = False
    if "flashcard_success_message" not in st.session_state:
        st.session_state.flashcard_success_message = None


def make_api_request(method: str, endpoint: str, **kwargs) -> Optional[Dict[str, Any]]:
    """
    Make API request with error handling.
    
    Args:
        method: HTTP method (get, post, delete)
        endpoint: API endpoint
        **kwargs: Additional arguments for requests
        
    Returns:
        Response JSON or None if error
    """
    url = f"{API_BASE_URL}{endpoint}"
    try:
        if method.lower() == "get":
            response = requests.get(url, **kwargs)
        elif method.lower() == "post":
            response = requests.post(url, json=kwargs.get("json"), **{k: v for k, v in kwargs.items() if k != "json"})
        elif method.lower() == "delete":
            response = requests.delete(url, **kwargs)
        else:
            st.error(f"Unsupported HTTP method: {method}")
            return None
        
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        st.error(f"API Error: {e}")
        return None


def home_page():
    """Render home page."""
    st.title("🎓 Adaptive Study Planner")
    st.markdown("---")
    
    st.markdown("""
    ## Welcome to Adaptive Study Planner
    
    An intelligent spaced repetition system that combines the proven **SM-2 algorithm** 
    with **machine learning** to optimize your learning schedule.
    
    ### Features
    - 📚 **ML-Powered Scheduling**: Predicts recall probability using XGBoost
    - 🧠 **SM-2 Algorithm**: Proven spaced repetition methodology
    - 📊 **Analytics Dashboard**: Track your learning progress
    - ⚡ **Adaptive Intervals**: Adjusts review timing based on your performance
    
    ### How It Works
    1. Study flashcards with quality ratings (0-5)
    2. Our ML model predicts your recall probability
    3. The scheduler adjusts review intervals intelligently
    4. Track your progress with detailed analytics
    """)
    
    st.markdown("---")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("🚀 Quick Start")
        if st.button("Initialize Demo Account", type="primary", use_container_width=True):
            with st.spinner("⏳ Creating demo account..."):
                result = make_api_request("post", "/init_demo")
                if result:
                    st.session_state.user_id = result["user_id"]
                    st.success(f"✅ Demo account created! User ID: {result['user_id']}")
                    st.balloons()
                    st.rerun()
                else:
                    st.error("❌ Failed to create demo account")
    
    with col2:
        st.subheader("👤 Existing User")
        user_id_input = st.number_input("Enter User ID", min_value=1, step=1)
        if st.button("🔑 Login", type="primary", use_container_width=True):
            with st.spinner("⏳ Verifying user..."):
                # Verify user exists
                users = make_api_request("get", "/users")
                if users:
                    user_ids = [u["id"] for u in users]
                    if user_id_input in user_ids:
                        st.session_state.user_id = int(user_id_input)
                        st.success(f"✅ Logged in as User {user_id_input}!")
                        st.rerun()
                    else:
                        st.error("❌ User ID not found")
                else:
                    st.error("❌ Failed to fetch users")
    
    # Show existing users with delete option
    users = make_api_request("get", "/users")
    if users:
        st.markdown("### 👥 Existing Users")
        st.caption("💡 Click Login to use an account, or Delete to remove it")
        
        # Display users in a more interactive way
        for user in users:
            with st.container():
                col1, col2, col3, col4 = st.columns([3, 1, 1, 1])
                with col1:
                    user_display = f"**User {user['id']}**: {user['name']}"
                    if st.session_state.user_id == user['id']:
                        user_display += " 👈 *Currently logged in*"
                    st.markdown(f"{user_display}  \n*Created: {user['created_at'][:10]}*")
                with col2:
                    if st.button("🔑 Login", key=f"login_{user['id']}", use_container_width=True):
                        with st.spinner("⏳ Logging in..."):
                            st.session_state.user_id = user['id']
                            st.success(f"✅ Logged in as User {user['id']}!")
                            st.rerun()
                with col3:
                    # Delete button with confirmation
                    delete_key = f"delete_{user['id']}"
                    confirm_key = f"confirm_delete_{user['id']}"
                    
                    # Check if confirmation is needed
                    if st.session_state.get(confirm_key, False):
                        # Show confirmation button
                        if st.button("⚠️ Confirm", key=f"confirm_{user['id']}", use_container_width=True, type="secondary"):
                            with st.spinner(f"⏳ Deleting user {user['id']}..."):
                                result = make_api_request("delete", f"/users/{user['id']}")
                                if result:
                                    st.success(f"✅ User {user['id']} deleted successfully!")
                                    # Clear confirmation flag
                                    st.session_state[confirm_key] = False
                                    # If deleted user was logged in, clear session
                                    if st.session_state.user_id == user['id']:
                                        st.session_state.user_id = None
                                    st.rerun()
                                else:
                                    st.error(f"❌ Failed to delete user {user['id']}")
                                    st.session_state[confirm_key] = False
                    else:
                        # Show delete button
                        if st.button("🗑️ Delete", key=delete_key, use_container_width=True, type="secondary"):
                            st.session_state[confirm_key] = True
                            st.warning(f"⚠️ Click 'Confirm' to delete User {user['id']}")
                            st.rerun()
                with col4:
                    # Clear confirmation flag if user clicks elsewhere
                    pass
                st.markdown("---")


def study_session_page():
    """Render study session page."""
    st.title("📖 Study Session")
    st.markdown("---")
    
    if st.session_state.user_id is None:
        st.warning("Please login from the Home page first.")
        return
    
    user_id = st.session_state.user_id
    
    # Get available topics
    topics_data = make_api_request("get", f"/user/{user_id}/topics")
    available_topics = ["All Topics"]
    if topics_data and "topics" in topics_data:
        available_topics.extend(topics_data["topics"])
    
    # Topic selection with delete option
    col1, col2 = st.columns([3, 1])
    with col1:
        selected_topic = st.selectbox(
            "📚 Select Topic to Study",
            available_topics,
            index=available_topics.index(st.session_state.selected_topic) if st.session_state.selected_topic in available_topics else 0,
            key="topic_selector"
        )
        st.session_state.selected_topic = selected_topic
    
    with col2:
        if st.button("🔄 Refresh Queue", use_container_width=True):
            st.session_state.queue = []
            st.success("✅ Queue refreshed!")
            st.rerun()
    
    # Show delete button for selected topic (if not "All Topics")
    if selected_topic != "All Topics":
        delete_topic_key = f"delete_topic_{selected_topic}"
        confirm_delete_key = f"confirm_delete_topic_{selected_topic}"
        
        col1, col2 = st.columns([3, 1])
        with col2:
            if st.session_state.get(confirm_delete_key, False):
                if st.button("⚠️ Confirm Delete", key=f"confirm_topic_{selected_topic}", use_container_width=True, type="secondary"):
                    with st.spinner(f"⏳ Deleting topic '{selected_topic}'..."):
                        result = make_api_request("delete", f"/user/{user_id}/topics/{selected_topic}")
                        if result:
                            st.success(f"✅ Topic '{selected_topic}' deleted! ({result.get('items_deleted', 0)} flashcards removed)")
                            st.session_state[confirm_delete_key] = False
                            st.session_state.selected_topic = "All Topics"
                            st.session_state.queue = []
                            st.rerun()
                        else:
                            st.error(f"❌ Failed to delete topic '{selected_topic}'")
                            st.session_state[confirm_delete_key] = False
            else:
                if st.button(f"❌ Delete '{selected_topic}'", key=delete_topic_key, use_container_width=True, type="secondary"):
                    st.session_state[confirm_delete_key] = True
                    st.warning(f"⚠️ Click 'Confirm Delete' to permanently delete all flashcards in topic '{selected_topic}'")
                    st.rerun()
    
    # Show all topics with delete buttons
    if len(available_topics) > 1:  # More than just "All Topics"
        with st.expander("🗑️ Manage Topics (Delete)"):
            st.caption("Click the ❌ button next to a topic to delete all flashcards in that topic")
            for topic in available_topics[1:]:  # Skip "All Topics"
                topic_delete_key = f"delete_topic_list_{topic}"
                topic_confirm_key = f"confirm_delete_topic_list_{topic}"
                
                col1, col2 = st.columns([4, 1])
                with col1:
                    st.markdown(f"**{topic}**")
                with col2:
                    if st.session_state.get(topic_confirm_key, False):
                        if st.button("⚠️ Confirm", key=f"confirm_list_{topic}", use_container_width=True):
                            with st.spinner(f"⏳ Deleting topic '{topic}'..."):
                                result = make_api_request("delete", f"/user/{user_id}/topics/{topic}")
                                if result:
                                    st.success(f"✅ Deleted '{topic}' ({result.get('items_deleted', 0)} cards)")
                                    st.session_state[topic_confirm_key] = False
                                    st.session_state.queue = []
                                    if st.session_state.selected_topic == topic:
                                        st.session_state.selected_topic = "All Topics"
                                    st.rerun()
                                else:
                                    st.error(f"❌ Failed to delete '{topic}'")
                                    st.session_state[topic_confirm_key] = False
                    else:
                        if st.button("❌", key=topic_delete_key, use_container_width=True):
                            st.session_state[topic_confirm_key] = True
                            st.warning(f"⚠️ Click 'Confirm' to delete '{topic}'")
                            st.rerun()
    
    # Load queue - reload if topic changed or queue is empty
    topic_changed = st.session_state.selected_topic != selected_topic
    if topic_changed:
        st.session_state.selected_topic = selected_topic
    
    if not st.session_state.queue or topic_changed:
        with st.spinner("Loading study queue..."):
            topic_param = None if selected_topic == "All Topics" else selected_topic
            params = {"k": 50}
            if topic_param:
                params["topic"] = topic_param
            queue_data = make_api_request("get", f"/user/{user_id}/queue", params=params)
            if queue_data:
                st.session_state.queue = queue_data["items"]
                st.session_state.current_item_index = 0
                st.session_state.show_answer = False
    
    if not st.session_state.queue:
        st.info("No items in queue. All caught up! 🎉")
        if st.button("Refresh Queue"):
            st.session_state.queue = []
            st.rerun()
        return
    
    # Get current item
    current_index = st.session_state.current_item_index
    if current_index >= len(st.session_state.queue):
        st.session_state.current_item_index = 0
        current_index = 0
    
    current_item = st.session_state.queue[current_index]
    
    # Progress indicator
    progress = (current_index + 1) / len(st.session_state.queue)
    col1, col2 = st.columns([4, 1])
    with col1:
        st.progress(progress)
    with col2:
        st.caption(f"**{current_index + 1} / {len(st.session_state.queue)}**")
    
    # Card display with better styling
    st.markdown("<br>", unsafe_allow_html=True)
    
    # Flashcard container with card-like styling
    card_style = """
    <style>
    .flashcard {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 40px;
        border-radius: 20px;
        box-shadow: 0 10px 30px rgba(0,0,0,0.2);
        color: white;
        min-height: 300px;
        display: flex;
        flex-direction: column;
        justify-content: center;
        margin: 20px 0;
    }
    .flashcard-front {
        font-size: 24px;
        font-weight: bold;
        text-align: center;
        margin-bottom: 20px;
    }
    .flashcard-back {
        font-size: 20px;
        text-align: center;
        margin-top: 20px;
        padding-top: 20px;
        border-top: 2px solid rgba(255,255,255,0.3);
    }
    .flashcard-topic {
        font-size: 14px;
        opacity: 0.9;
        text-align: center;
        margin-bottom: 10px;
        text-transform: uppercase;
        letter-spacing: 1px;
    }
    </style>
    """
    st.markdown(card_style, unsafe_allow_html=True)
    
    # Topic badge
    topic = current_item.get("topic", "General")
    
    # Flashcard
    if not st.session_state.show_answer:
        # Front of card
        st.markdown(
            f"""
            <div class="flashcard">
                <div class="flashcard-topic">📚 {topic}</div>
                <div class="flashcard-front">{current_item['front']}</div>
            </div>
            """,
            unsafe_allow_html=True
        )
        
        col1, col2, col3 = st.columns([1, 2, 1])
        with col2:
            if st.button("🔄 Reveal Answer", type="primary", use_container_width=True, key="reveal_btn"):
                st.session_state.show_answer = True
                st.rerun()
    else:
        # Back of card (answer)
        st.markdown(
            f"""
            <div class="flashcard">
                <div class="flashcard-topic">📚 {topic}</div>
                <div class="flashcard-front">{current_item['front']}</div>
                <div class="flashcard-back">{current_item['back']}</div>
            </div>
            """,
            unsafe_allow_html=True
        )
            
        # Metrics and rating section
        st.markdown("<br>", unsafe_allow_html=True)
        
        # Show recall probability and stats
        col1, col2, col3 = st.columns(3)
        recall_prob = current_item.get("predicted_recall", 0.5)
        with col1:
            st.metric("🎯 Predicted Recall", f"{recall_prob:.1%}")
        with col2:
            priority = current_item.get("priority", 0.5)
            st.metric("⚡ Priority", f"{priority:.2f}")
        with col3:
            due_date = current_item.get("due_date")
            if due_date:
                st.metric("📅 Due Date", due_date[:10])
            else:
                st.metric("📅 Status", "New")
        
        st.markdown("---")
        
        # Quality rating buttons
        st.markdown("### 💭 How well did you remember?")
        st.markdown("Rate your performance to help the system schedule your next review:")
        
        col1, col2, col3, col4, col5, col6 = st.columns(6)
        
        quality_ratings = [
            (0, "❌", "Complete Blackout"),
            (1, "😕", "Incorrect"),
            (2, "🤔", "Hard"),
            (3, "😐", "Good"),
            (4, "😊", "Easy"),
            (5, "🎉", "Perfect"),
        ]
        
        selected_quality = None
        for i, (quality, emoji, label) in enumerate(quality_ratings):
            with [col1, col2, col3, col4, col5, col6][i]:
                if st.button(f"{emoji}\n{quality}", key=f"quality_{quality}", use_container_width=True):
                    selected_quality = quality
        
        if selected_quality is not None:
            # Submit answer
            with st.spinner("⏳ Submitting answer..."):
                result = make_api_request(
                    "post",
                    f"/user/{user_id}/answer",
                    json={
                        "item_id": current_item["item_id"],
                        "quality": selected_quality,
                        "response_time": None,  # Could add timing
                    },
                )
                
                if result:
                    st.success("✅ Answer submitted successfully!")
                    
                    # Update queue
                    st.session_state.queue.pop(current_index)
                    if st.session_state.current_item_index >= len(st.session_state.queue):
                        st.session_state.current_item_index = 0
                    st.session_state.show_answer = False
                    
                    # Show next review time
                    next_review = result["updated_state"]["next_review"]
                    st.info(f"📅 Next review: {next_review}")
                    
                    st.rerun()
                else:
                    st.error("❌ Failed to submit answer. Please try again.")
        
        # Navigation buttons
        st.markdown("---")
        nav_col1, nav_col2, nav_col3 = st.columns([1, 2, 1])
        with nav_col1:
            if st.button("⬅️ Previous", use_container_width=True, disabled=(current_index == 0)):
                if current_index > 0:
                    st.session_state.current_item_index -= 1
                    st.session_state.show_answer = False
                    st.rerun()
        with nav_col2:
            st.markdown("")
        with nav_col3:
            if st.button("Next ➡️", use_container_width=True, disabled=(current_index >= len(st.session_state.queue) - 1)):
                if current_index < len(st.session_state.queue) - 1:
                    st.session_state.current_item_index += 1
                    st.session_state.show_answer = False
                    st.rerun()
    
    # Keyboard shortcuts info
    st.markdown("---")
    with st.expander("⌨️ Keyboard Shortcuts"):
        st.markdown("""
        - **Space**: Reveal answer
        - **0-5**: Rate quality (0=blackout, 5=perfect)
        - **N**: Next card
        - **P**: Previous card
        """)


def dashboard_page():
    """Render analytics dashboard."""
    st.title("📊 Dashboard")
    st.markdown("---")
    
    if st.session_state.user_id is None:
        st.warning("Please login from the Home page first.")
        return
    
    user_id = st.session_state.user_id
    
    # Get user stats
    with st.spinner("Loading statistics..."):
        stats = make_api_request("get", f"/user/{user_id}/stats")
    
    if not stats:
        st.error("Failed to load statistics")
        return
    
    # Key metrics
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("Current Streak", f"{stats['streak']} days 🔥")
    with col2:
        st.metric("Average Accuracy", f"{stats['avg_accuracy']:.1%}")
    with col3:
        st.metric("Reviews Completed", f"{stats['reviews_completed']}")
    with col4:
        st.metric("Time Spent", f"{stats['time_spent_minutes']:.1f} min")
    
    st.markdown("---")
    
    # Item status
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("New Items", stats["items_new"])
    with col2:
        st.metric("Learning", stats["items_learning"])
    with col3:
        st.metric("Mastered", stats["items_mastered"])
    
    st.markdown("---")
    
    # Daily reviews chart
    st.subheader("Daily Reviews (Last 30 Days)")
    daily_reviews = stats.get("daily_reviews", {})
    if daily_reviews:
        dates = list(daily_reviews.keys())
        counts = list(daily_reviews.values())
        
        fig = go.Figure()
        fig.add_trace(go.Scatter(
            x=dates,
            y=counts,
            mode="lines+markers",
            name="Reviews",
            line=dict(color="#1f77b4", width=2),
        ))
        fig.update_layout(
            xaxis_title="Date",
            yaxis_title="Number of Reviews",
            hovermode="x unified",
            height=400,
        )
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("No review data available yet")
    
    # Accuracy trend chart
    st.subheader("📈 Accuracy Trend Over Time")
    with st.spinner("Loading accuracy data..."):
        accuracy_data = make_api_request("get", f"/user/{user_id}/analytics/accuracy")
        if accuracy_data and accuracy_data.get("dates"):
            dates = accuracy_data["dates"]
            accuracies = [a * 100 for a in accuracy_data["accuracies"]]  # Convert to percentage
            
            fig = go.Figure()
            fig.add_trace(go.Scatter(
                x=dates,
                y=accuracies,
                mode="lines+markers",
                name="Accuracy",
                line=dict(color="#2ecc71", width=3),
                marker=dict(size=6),
                fill="tonexty",
                fillcolor="rgba(46, 204, 113, 0.1)"
            ))
            fig.update_layout(
                xaxis_title="Date",
                yaxis_title="Accuracy (%)",
                hovermode="x unified",
                height=400,
                yaxis=dict(range=[0, 100])
            )
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("No accuracy data available yet. Start studying to see your progress!")
    
    # Retention curve
    st.subheader("🧠 Retention Curve")
    with st.spinner("Loading retention data..."):
        retention_data = make_api_request("get", f"/user/{user_id}/analytics/retention")
        if retention_data and retention_data.get("days"):
            days = retention_data["days"]
            retention_rates = [r * 100 for r in retention_data["retention_rate"]]  # Convert to percentage
            
            fig = go.Figure()
            fig.add_trace(go.Scatter(
                x=days,
                y=retention_rates,
                mode="lines+markers",
                name="Retention Rate",
                line=dict(color="#9b59b6", width=3),
                marker=dict(size=6),
                fill="tonexty",
                fillcolor="rgba(155, 89, 182, 0.1)"
            ))
            fig.update_layout(
                xaxis_title="Days Since First Review",
                yaxis_title="Retention Rate (%)",
                hovermode="x unified",
                height=400,
                yaxis=dict(range=[0, 100])
            )
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("No retention data available yet. Keep studying to build your retention curve!")
    
    # Refresh button with visual feedback
    col1, col2 = st.columns([1, 4])
    with col1:
        if st.button("🔄 Refresh Dashboard", use_container_width=True):
            st.success("✅ Dashboard refreshed!")
            st.rerun()


def create_flashcards_page():
    """Render flashcard creation page."""
    st.title("📝 Create Flashcards")
    st.markdown("---")
    
    if st.session_state.user_id is None:
        st.warning("Please login from the Home page first.")
        return
    
    user_id = st.session_state.user_id
    
    # Hero section with prominent AI option
    st.markdown("""
    <div style='background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); padding: 20px; border-radius: 10px; margin-bottom: 20px;'>
        <h2 style='color: white; margin: 0;'>🤖 AI Question Maker</h2>
        <p style='color: white; margin: 10px 0 0 0; font-size: 16px;'>
            Just copy and paste your textbook, notes, or any study material! 
            Our AI will automatically create flashcards for you.
        </p>
    </div>
    """, unsafe_allow_html=True)
    
    # Method selection with better styling
    st.markdown("### Choose Your Method:")
    method = st.radio(
        "Select how you want to create flashcards:",
        ["🤖 AI Generation from Notes (Recommended)", "📋 Manual Q&A Format"],
        horizontal=False,
        key="generation_method"
    )
    
    # Extract method type
    if "AI Generation" in method:
        method_type = "ai"
    else:
        method_type = "qa"
    
    st.markdown("---")
    
    # Show success message if exists
    if st.session_state.flashcard_success_message:
        msg = st.session_state.flashcard_success_message
        st.success(msg["message"])
        if msg.get("preview"):
            with st.expander("👀 Preview Generated Cards"):
                for i, card in enumerate(msg["preview"], 1):
                    st.markdown(f"**{i}. {card['question']}**")
                    st.markdown(f"   → {card['answer']}")
        # Clear message after showing
        st.session_state.flashcard_success_message = None
    
    if method_type == "qa":
        st.markdown("### 📋 Manual Q&A Format")
        st.info("💡 **Tip**: Use this if you already have questions and answers ready. For automatic generation from notes, use the AI option above!")
        st.markdown("""
        Enter your flashcards in this format:
        ```
        Q: What is React?
        A: A JavaScript library for building user interfaces
        
        Q: What is a component?
        A: A reusable piece of UI code
        ```
        
        **Alternative formats also supported:**
        - `Question: ... Answer: ...`
        - `? Question ! Answer`
        """)
        
        col1, col2 = st.columns([3, 1])
        with col1:
            topic = st.text_input("📚 Topic/Category", value="General", key="topic_qa")
        with col2:
            st.markdown("<br>", unsafe_allow_html=True)
        
        # Handle clear flag
        if st.session_state.clear_qa_flag:
            content_value = ""
            st.session_state.clear_qa_flag = False
        else:
            content_value = st.session_state.get("content_qa", "")
        
        content = st.text_area(
            "Enter Q&A pairs:",
            height=300,
            placeholder="Q: What is React?\nA: A JavaScript library for building user interfaces\n\nQ: What is a component?\nA: A reusable piece of UI code",
            key="content_qa",
            value=content_value
        )
        
        col1, col2, col3 = st.columns([2, 1, 1])
        with col1:
            if st.button("✨ Generate Flashcards", type="primary", use_container_width=True, key="generate_qa"):
                if content and topic:
                    with st.spinner("⏳ Generating flashcards..."):
                        result = make_api_request(
                            "post",
                            f"/user/{user_id}/generate-flashcards",
                            json={
                                "topic": topic,
                                "content": content,
                                "generation_method": "qa_format"
                            }
                        )
                        if result:
                            # Store success message in session state
                            st.session_state.flashcard_success_message = {
                                "type": "success",
                                "message": f"✅ Created {result['cards_created']} flashcards in topic '{result['topic']}'!",
                                "preview": result.get("preview", [])
                            }
                            st.balloons()
                            
                            # Clear content after successful generation
                            st.session_state.clear_qa_flag = True
                            st.rerun()
                else:
                    st.error("❌ Please enter both topic and content!")
        with col2:
            if st.button("🔄 Clear", use_container_width=True, key="clear_qa"):
                st.session_state.clear_qa_flag = True
                st.rerun()
    
    else:  # AI Generation
        st.markdown("### 🤖 AI Question Maker - Just Paste Your Notes!")
        st.success("✨ **Perfect for textbooks, lecture notes, articles, or any study material!**")
        st.markdown("""
        **How it works:**
        1. 📚 Copy any text from your textbook, notes, or study material
        2. 📋 Paste it in the box below
        3. ✨ Click "Generate" and watch the AI create flashcards automatically!
        
        **The AI will automatically:**
        - 📖 Extract key definitions and concepts
        - 🔍 Identify important facts and relationships
        - ❓ Generate question-answer pairs
        - 🎯 Create focused study cards
        
        **Perfect for:**
        - 📚 Textbook chapters
        - 📝 Lecture notes
        - 📄 Study guides
        - 🌐 Online articles
        - 📑 PDF content
        """)
        
        col1, col2 = st.columns([2, 1])
        with col1:
            topic = st.text_input("📚 Topic/Category", value="General", key="topic_ai", help="Organize your flashcards by topic (e.g., 'Biology', 'History', 'Math')")
        with col2:
            num_cards = st.number_input("🎯 Number of cards to generate", min_value=5, max_value=50, value=10, key="num_cards", help="How many flashcards should the AI create?")
        
        # Handle clear flag
        if st.session_state.clear_ai_flag:
            content_value = ""
            st.session_state.clear_ai_flag = False
        else:
            content_value = st.session_state.get("content_ai", "")
        
        content = st.text_area(
            "📋 Paste Your Study Material Here:",
            height=400,
            placeholder="""Just paste your textbook, notes, or any study material here!

Example:
React is a JavaScript library for building user interfaces. It was created by Facebook and is used to build single-page applications. Components are reusable pieces of UI code that can be composed together. JSX is a syntax extension for JavaScript that looks similar to HTML. State is data that changes over time in a component, and when state changes, React re-renders the component. Props are read-only properties passed from parent to child components.

The AI will automatically extract key concepts and create flashcards like:
- Q: What is React? A: A JavaScript library for building user interfaces
- Q: What are components? A: Reusable pieces of UI code
- And many more!""",
            key="content_ai",
            value=content_value,
            help="Paste any text - the AI will automatically create flashcards from it!"
        )
        
        st.markdown("<br>", unsafe_allow_html=True)
        col1, col2, col3 = st.columns([3, 1, 1])
        with col1:
            if st.button("✨ Generate Flashcards with AI", type="primary", use_container_width=True, key="generate_ai"):
                if content and topic:
                    with st.spinner(f"⏳ AI is generating {num_cards} flashcards... This may take a moment."):
                        result = make_api_request(
                            "post",
                            f"/user/{user_id}/generate-flashcards",
                            json={
                                "topic": topic,
                                "content": content,
                                "generation_method": "ai_generated",
                                "num_cards": num_cards
                            }
                        )
                        if result:
                            # Store success message in session state
                            st.session_state.flashcard_success_message = {
                                "type": "success",
                                "message": f"✅ Created {result['cards_created']} flashcards in topic '{result['topic']}'!",
                                "preview": result.get("preview", [])
                            }
                            st.balloons()
                            
                            # Clear content after successful generation
                            st.session_state.clear_ai_flag = True
                            st.rerun()
                        else:
                            st.error("❌ Failed to generate flashcards. Please try again.")
                else:
                    st.error("❌ Please enter both topic and content!")
        with col2:
            if st.button("🔄 Clear", use_container_width=True, key="clear_ai"):
                st.session_state.clear_ai_flag = True
                st.rerun()
    
    st.markdown("---")
    st.info("💡 **Tip**: After creating flashcards, go to 'Study Session' to start reviewing them!")


def main():
    """Main application entry point."""
    st.set_page_config(
        page_title="Adaptive Study Planner",
        page_icon="🎓",
        layout="wide",
        initial_sidebar_state="expanded",
    )
    
    init_session_state()
    
    # Sidebar navigation
    with st.sidebar:
        st.title("🎓 Navigation")
        page = st.radio(
            "Select Page",
            ["Home", "Create Flashcards", "Study Session", "Dashboard"],
            index=0 if st.session_state.user_id is None else 1,
        )
        
        if st.session_state.user_id:
            st.markdown("---")
            st.info(f"Logged in as User {st.session_state.user_id}")
            if st.button("Logout"):
                st.session_state.user_id = None
                st.session_state.queue = []
                st.session_state.current_item_index = 0
                st.session_state.show_answer = False
                st.rerun()
    
    # Route to appropriate page
    if page == "Home":
        home_page()
    elif page == "Create Flashcards":
        create_flashcards_page()
    elif page == "Study Session":
        study_session_page()
    elif page == "Dashboard":
        dashboard_page()


if __name__ == "__main__":
    main()

