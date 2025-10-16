import streamlit as st
import requests
import plotly.graph_objects as go
import json

API_URL = "http://localhost:8000"

# Page config
st.set_page_config(
    page_title="Ad Performance Analyzer",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for enhanced UI
st.markdown("""
<style>
    /* Main styling */
    .main {
        padding: 2rem;
    }
    
    /* Header styling */
    .main-header {
        font-size: 2.5rem;
        font-weight: 700;
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        text-align: center;
        margin-bottom: 1rem;
    }
    
    .sub-header {
        font-size: 1.8rem;
        font-weight: 600;
        color: #2c3e50;
        margin-top: 2rem;
        margin-bottom: 1.5rem;
        border-bottom: 3px solid #667eea;
        padding-bottom: 0.5rem;
    }
    
    /* Info boxes */
    .info-box {
        background: linear-gradient(135deg, #667eea15 0%, #764ba215 100%);
        padding: 1.5rem;
        border-radius: 12px;
        border-left: 4px solid #667eea;
        margin-bottom: 1.5rem;
        box-shadow: 0 2px 8px rgba(0,0,0,0.08);
    }
    
    .success-box {
        background: linear-gradient(135deg, #d4edda 0%, #c3e6cb 100%);
        padding: 1.5rem;
        border-radius: 12px;
        border-left: 4px solid #28a745;
        margin-bottom: 1.5rem;
        box-shadow: 0 2px 8px rgba(0,0,0,0.08);
    }
    
    /* Column card styling */
    .column-card {
        background: #ffffff;
        padding: 1.5rem;
        border-radius: 12px;
        border: 2px solid #e9ecef;
        margin-bottom: 1.5rem;
        transition: all 0.3s ease;
        box-shadow: 0 2px 4px rgba(0,0,0,0.05);
    }
    
    .column-card:hover {
        transform: translateY(-2px);
        box-shadow: 0 8px 16px rgba(102, 126, 234, 0.15);
        border-color: #667eea;
    }
    
    .column-header {
        display: flex;
        align-items: center;
        margin-bottom: 1rem;
    }
    
    .column-name {
        font-weight: 700;
        color: #667eea;
        font-size: 1.2rem;
        flex-grow: 1;
    }
    
    .column-icon {
        font-size: 1.5rem;
        margin-right: 0.5rem;
    }
    
    /* Badges */
    .badge {
        display: inline-block;
        padding: 0.35rem 0.85rem;
        border-radius: 20px;
        font-size: 0.8rem;
        font-weight: 600;
        margin-left: 0.5rem;
    }
    
    .badge-numeric {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
    }
    
    .badge-text {
        background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);
        color: white;
    }
    
    .badge-date {
        background: linear-gradient(135deg, #4facfe 0%, #00f2fe 100%);
        color: white;
    }
    
    /* Metrics display */
    .metric-container {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 1.5rem;
        border-radius: 12px;
        color: white;
        text-align: center;
        box-shadow: 0 4px 12px rgba(102, 126, 234, 0.3);
    }
    
    .metric-value {
        font-size: 2rem;
        font-weight: 700;
        margin: 0.5rem 0;
    }
    
    .metric-label {
        font-size: 0.9rem;
        opacity: 0.9;
        text-transform: uppercase;
        letter-spacing: 1px;
    }
    
    /* Button styling */
    .stButton > button {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        font-weight: 600;
        padding: 0.75rem 2rem;
        border-radius: 25px;
        border: none;
        font-size: 1.05rem;
        box-shadow: 0 4px 12px rgba(102, 126, 234, 0.4);
        transition: all 0.3s ease;
    }
    
    .stButton > button:hover {
        transform: translateY(-2px);
        box-shadow: 0 6px 20px rgba(102, 126, 234, 0.6);
    }
    
    /* Text area styling */
    .stTextArea > div > div > textarea {
        border-radius: 8px;
        border: 2px solid #e9ecef;
        transition: border-color 0.3s ease;
    }
    
    .stTextArea > div > div > textarea:focus {
        border-color: #667eea;
        box-shadow: 0 0 0 3px rgba(102, 126, 234, 0.1);
    }
    
    /* Tab styling */
    .stTabs [data-baseweb="tab-list"] {
        gap: 1rem;
    }
    
    .stTabs [data-baseweb="tab"] {
        background-color: transparent;
        border-radius: 8px 8px 0 0;
        padding: 0.75rem 1.5rem;
        font-weight: 600;
    }
    
    .stTabs [aria-selected="true"] {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
    }
    
    /* Divider */
    hr {
        border: none;
        height: 2px;
        background: linear-gradient(90deg, transparent, #667eea, transparent);
        margin: 2rem 0;
    }
    
    /* Progress indicator */
    .progress-steps {
        display: flex;
        justify-content: space-between;
        margin: 2rem 0;
        padding: 0 2rem;
    }
    
    .step {
        flex: 1;
        text-align: center;
        position: relative;
    }
    
    .step-number {
        width: 40px;
        height: 40px;
        border-radius: 50%;
        background: #e9ecef;
        color: #6c757d;
        display: inline-flex;
        align-items: center;
        justify-content: center;
        font-weight: 700;
        margin-bottom: 0.5rem;
    }
    
    .step-active .step-number {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
    }
    
    .step-completed .step-number {
        background: #28a745;
        color: white;
    }
</style>
""", unsafe_allow_html=True)

st.markdown('<h1 class="main-header">📊 Ad Performance Analyzer</h1>', unsafe_allow_html=True)
st.markdown('<p style="text-align: center; color: #6c757d; font-size: 1.1rem; margin-bottom: 2rem;">Powered by LangGraph AI Agent for Meta & Google Ads</p>', unsafe_allow_html=True)

# Initialize session state
if "session_id" not in st.session_state:
    st.session_state.session_id = None
if "chat_history" not in st.session_state:
    st.session_state.chat_history = []
if "column_descriptions" not in st.session_state:
    st.session_state.column_descriptions = None
if "agent_initialized" not in st.session_state:
    st.session_state.agent_initialized = False
if "csv_info" not in st.session_state:
    st.session_state.csv_info = None

# Sidebar - File Upload
with st.sidebar:
    st.header("📁 Upload CSV")
    uploaded_file = st.file_uploader("Upload Meta/Google Ads CSV", type=['csv'])
    
    if uploaded_file and st.session_state.session_id is None:
        # Upload to backend
        with st.spinner("Uploading and analyzing CSV..."):
            files = {"file": uploaded_file.getvalue()}
            response = requests.post(f"{API_URL}/upload-csv", files={"file": uploaded_file})
            
            if response.status_code == 200:
                data = response.json()
                st.session_state.session_id = data["session_id"]
                st.session_state.column_descriptions = data.get("column_descriptions", {})
                st.session_state.csv_info = {
                    "filename": data.get("filename"),
                    "rows": data.get("row_count"),
                    "columns": data.get("column_count")
                }
                st.success("✅ CSV uploaded successfully!")
                st.rerun()
            else:
                st.error("Failed to upload CSV")
    
    if st.session_state.session_id:
        st.info(f"📊 **{st.session_state.csv_info['filename']}**")
        st.caption(f"Rows: {st.session_state.csv_info['rows']} | Columns: {st.session_state.csv_info['columns']}")
        
        if st.session_state.agent_initialized:
            st.success("✅ Agent Initialized")
        else:
            st.warning("⚠️ Please review and initialize")
        
        if st.button("🔄 Upload New CSV"):
            st.session_state.session_id = None
            st.session_state.chat_history = []
            st.session_state.column_descriptions = None
            st.session_state.agent_initialized = False
            st.session_state.csv_info = None
            st.rerun()

# Step 1: Column Description Editor (if CSV uploaded but not initialized)
if st.session_state.session_id and not st.session_state.agent_initialized:
    
    # Progress indicator
    st.markdown("""
    <div class="progress-steps">
        <div class="step step-completed">
            <div class="step-number">✓</div>
            <div>Upload CSV</div>
        </div>
        <div class="step step-active">
            <div class="step-number">2</div>
            <div>Review Descriptions</div>
        </div>
        <div class="step">
            <div class="step-number">3</div>
            <div>Start Analysis</div>
        </div>
    </div>
    """, unsafe_allow_html=True)
    
    # Success message
    st.markdown(f"""
    <div class="success-box">
        <strong>✅ CSV Analyzed Successfully!</strong><br>
        Your file has been processed and column descriptions have been auto-generated using AI.
    </div>
    """, unsafe_allow_html=True)
    
    # CSV Info metrics
    col1, col2, col3 = st.columns(3)
    with col1:
        st.markdown(f"""
        <div class="metric-container">
            <div class="metric-label">Filename</div>
            <div class="metric-value">📄</div>
            <div>{st.session_state.csv_info.get('filename', 'N/A')}</div>
        </div>
        """, unsafe_allow_html=True)
    with col2:
        st.markdown(f"""
        <div class="metric-container">
            <div class="metric-label">Total Rows</div>
            <div class="metric-value">{st.session_state.csv_info.get('rows', 0):,}</div>
            <div>Data Points</div>
        </div>
        """, unsafe_allow_html=True)
    with col3:
        st.markdown(f"""
        <div class="metric-container">
            <div class="metric-label">Columns</div>
            <div class="metric-value">{st.session_state.csv_info.get('columns', 0)}</div>
            <div>Metrics</div>
        </div>
        """, unsafe_allow_html=True)
    
    st.markdown("<br>", unsafe_allow_html=True)
    
    # Section header
    st.markdown('<h2 class="sub-header">🔍 Review & Customize Column Descriptions</h2>', unsafe_allow_html=True)
    
    st.markdown("""
    <div class="info-box">
        <strong>💡 Pro Tip:</strong> Enhance these AI-generated descriptions with your domain knowledge. 
        Better descriptions lead to more accurate insights and recommendations!
    </div>
    """, unsafe_allow_html=True)
    
    # Tabs for organization
    tab1, tab2 = st.tabs(["📝 Edit Descriptions", "👁️ Preview All"])
    
    with tab1:
        # Organize columns in 2-column grid
        all_columns = list(st.session_state.column_descriptions.keys())
        edited_descriptions = {}
        
        # Determine column icons and types
        def get_column_icon_and_badge(col_name):
            col_lower = col_name.lower()
            if any(word in col_lower for word in ['date', 'time', 'day', 'month', 'year']):
                return "📅", "date"
            elif any(word in col_lower for word in ['cost', 'spend', 'revenue', 'price', 'amount', 'click', 'impression', 'conversion', 'ctr', 'cpc', 'roas']):
                return "🔢", "numeric"
            else:
                return "📝", "text"
        
        # Create 2-column layout
        num_cols = len(all_columns)
        mid_point = (num_cols + 1) // 2
        
        col_left, col_right = st.columns(2, gap="large")
        
        # Left column
        with col_left:
            for col in all_columns[:mid_point]:
                icon, badge_type = get_column_icon_and_badge(col)
                badge_class = f"badge-{badge_type}"
                
                st.markdown(f"""
                <div class="column-card">
                    <div class="column-header">
                        <span class="column-icon">{icon}</span>
                        <span class="column-name">{col}</span>
                        <span class="badge {badge_class}">{badge_type.upper()}</span>
                    </div>
                </div>
                """, unsafe_allow_html=True)
                
                edited_descriptions[col] = st.text_area(
                    "Description",
                    value=st.session_state.column_descriptions[col],
                    key=f"desc_{col}",
                    height=100,
                    label_visibility="collapsed",
                    placeholder="Enter a detailed description..."
                )
                st.markdown("<br>", unsafe_allow_html=True)
        
        # Right column
        with col_right:
            for col in all_columns[mid_point:]:
                icon, badge_type = get_column_icon_and_badge(col)
                badge_class = f"badge-{badge_type}"
                
                st.markdown(f"""
                <div class="column-card">
                    <div class="column-header">
                        <span class="column-icon">{icon}</span>
                        <span class="column-name">{col}</span>
                        <span class="badge {badge_class}">{badge_type.upper()}</span>
                    </div>
                </div>
                """, unsafe_allow_html=True)
                
                edited_descriptions[col] = st.text_area(
                    "Description",
                    value=st.session_state.column_descriptions[col],
                    key=f"desc_{col}",
                    height=100,
                    label_visibility="collapsed",
                    placeholder="Enter a detailed description..."
                )
                st.markdown("<br>", unsafe_allow_html=True)
        
        # Store edited descriptions
        st.session_state.column_descriptions = edited_descriptions
    
    with tab2:
        st.markdown("### 📋 All Column Descriptions")
        st.caption("Quick preview of all your column descriptions")
        
        # Display in a clean table format
        for col, desc in st.session_state.column_descriptions.items():
            icon, badge_type = get_column_icon_and_badge(col)
            with st.expander(f"{icon} **{col}**", expanded=False):
                st.info(desc)
    
    # Initialize button
    st.markdown("<hr>", unsafe_allow_html=True)
    
    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        submit_button = st.button(
            "🚀 Initialize Agent & Start Analyzing",
            use_container_width=True,
            type="primary"
        )
        st.caption("✨ Click to finalize and start your AI-powered analysis")
    
    if submit_button:
        # Send descriptions to backend
        with st.spinner("🔧 Initializing LangGraph AI Agent..."):
            response = requests.post(
                f"{API_URL}/initialize-agent",
                json={
                    "session_id": st.session_state.session_id,
                    "column_descriptions": st.session_state.column_descriptions
                }
            )
            
            if response.status_code == 200 and response.json().get("success"):
                st.session_state.agent_initialized = True
                st.success("🎉 Agent initialized successfully! You can now ask questions.")
                st.rerun()
            else:
                st.error(f"❌ Failed to initialize agent: {response.json().get('error')}")

# Step 2: Chat Interface (only if agent is initialized)
elif st.session_state.agent_initialized:
    st.subheader("💬 Ask Questions About Your Ad Performance")
    
    # Display chat history
    for msg in st.session_state.chat_history:
        with st.chat_message(msg["role"]):
            st.write(msg["content"])
            
            # Show charts
            if "charts" in msg and msg["charts"]:
                for chart in msg["charts"]:
                    fig = go.Figure(chart["data"])
                    st.plotly_chart(fig)
            
            # Group all additional details under "Other Details" section
            has_other_details = (
                ("platform" in msg and msg["platform"]) or
                ("insights" in msg and msg["insights"])
            )
            
            if has_other_details:
                with st.expander("� Other Details", expanded=False):
                    # Show platform badge
                    if "platform" in msg and msg["platform"]:
                        platform = msg["platform"]
                        st.markdown("#### 📱 Platform Details")
                        if platform == "meta":
                            st.info("📘 Meta Ads (Facebook/Instagram) Analysis")
                        elif platform == "google":
                            st.info("🔍 Google Ads Analysis")
                        st.markdown("---")
                    
                    # Show insights
                    if "insights" in msg and msg["insights"]:
                        st.markdown("#### 🎯 Key Insights")
                        for insight in msg["insights"]:
                            st.write(f"• {insight}")

    # Query input
    if prompt := st.chat_input("Ask about your ad performance..."):
        # Add user message
        st.session_state.chat_history.append({"role": "user", "content": prompt})
        
        with st.chat_message("user"):
            st.write(prompt)
        
        # Call agent
        with st.chat_message("assistant"):
            with st.spinner("Analyzing..."):
                response = requests.post(
                    f"{API_URL}/run-agent",
                    json={"query": prompt, "session_id": st.session_state.session_id}
                )
                
                if response.status_code == 200:
                    result = response.json()
                    
                    # Show main answer (always visible)
                    st.write(result["answer"])
                    
                    # Show charts (always visible if available)
                    if result.get("charts"):
                        for chart in result["charts"]:
                            fig = go.Figure(chart["data"])
                            st.plotly_chart(fig)
                    
                    # Group all additional details under "Other Details" dropdown
                    has_other_details = (
                        result.get("platform") or
                        result.get("insights")
                    )
                    
                    if has_other_details:
                        with st.expander("� Other Details", expanded=False):
                            # Show platform badge
                            if result.get("platform"):
                                platform = result["platform"]
                                st.markdown("#### 📱 Platform Details")
                                if platform == "meta":
                                    st.info("📘 Meta Ads (Facebook/Instagram) Analysis")
                                elif platform == "google":
                                    st.info("🔍 Google Ads Analysis")
                                st.markdown("---")
                            
                            # Show insights
                            if result.get("insights"):
                                st.markdown("#### 🎯 Key Insights")
                                for insight in result["insights"]:
                                    st.write(f"• {insight}")
                    
                    # Add to history (including platform info)
                    st.session_state.chat_history.append({
                        "role": "assistant",
                        "content": result["answer"],
                        "platform": result.get("platform"),
                        "charts": result.get("charts", []),
                        "insights": result.get("insights", [])
                    })
                else:
                    st.error("Failed to get response from agent")
    
    # Example queries
    with st.expander("💡 Example Questions"):
        st.markdown("""
        **Performance Analysis:**
        - What are my top 5 performing campaigns?
        - Which campaigns have the worst CTR?
        - Calculate key metrics (CTR, CPC, ROAS)
        - Detect performance anomalies
        
        **Creative Optimization:**
        - How can I improve my ad creatives?
        - What creative changes should I make?
        - Analyze creative performance patterns
        
        **Budget & Efficiency:**
        - How is my budget allocated?
        - Which campaigns are most cost-efficient?
        - Where should I reallocate budget?
        """)

# Initial state - no CSV uploaded
else:
    st.markdown("""
    <div class="info-box">
        <h3>� Welcome to the Ad Performance Analyzer!</h3>
        <p>Get started by uploading your Meta or Google Ads CSV file from the sidebar.</p>
    </div>
    """, unsafe_allow_html=True)
    
    # Feature showcase
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.markdown("""
        <div style="text-align: center; padding: 2rem; background: #f8f9fa; border-radius: 12px; height: 100%;">
            <div style="font-size: 3rem; margin-bottom: 1rem;">🤖</div>
            <h4 style="color: #667eea;">AI-Powered Analysis</h4>
            <p style="color: #6c757d;">LangGraph multi-agent system for intelligent insights</p>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        st.markdown("""
        <div style="text-align: center; padding: 2rem; background: #f8f9fa; border-radius: 12px; height: 100%;">
            <div style="font-size: 3rem; margin-bottom: 1rem;">🎨</div>
            <h4 style="color: #667eea;">Creative Suggestions</h4>
            <p style="color: #6c757d;">Get actionable recommendations to improve your ads</p>
        </div>
        """, unsafe_allow_html=True)
    
    with col3:
        st.markdown("""
        <div style="text-align: center; padding: 2rem; background: #f8f9fa; border-radius: 12px; height: 100%;">
            <div style="font-size: 3rem; margin-bottom: 1rem;">📊</div>
            <h4 style="color: #667eea;">Deep Insights</h4>
            <p style="color: #6c757d;">Understand performance patterns and trends</p>
        </div>
        """, unsafe_allow_html=True)
    
    st.markdown("<br><br>", unsafe_allow_html=True)
    
    # How it works
    st.markdown('<h2 class="sub-header">🚀 How It Works</h2>', unsafe_allow_html=True)
    
    steps_col1, steps_col2 = st.columns(2, gap="large")
    
    with steps_col1:
        st.markdown("""
        <div style="padding: 1.5rem; background: white; border-radius: 12px; border-left: 4px solid #667eea; margin-bottom: 1rem;">
            <h4>1️⃣ Upload Your CSV</h4>
            <p style="color: #6c757d;">Click the sidebar and upload your Meta or Google Ads performance data.</p>
        </div>
        """, unsafe_allow_html=True)
        
        st.markdown("""
        <div style="padding: 1.5rem; background: white; border-radius: 12px; border-left: 4px solid #667eea; margin-bottom: 1rem;">
            <h4>3️⃣ Customize Descriptions</h4>
            <p style="color: #6c757d;">Add your domain knowledge to enhance AI understanding.</p>
        </div>
        """, unsafe_allow_html=True)
    
    with steps_col2:
        st.markdown("""
        <div style="padding: 1.5rem; background: white; border-radius: 12px; border-left: 4px solid #764ba2; margin-bottom: 1rem;">
            <h4>2️⃣ Review AI Descriptions</h4>
            <p style="color: #6c757d;">Our AI automatically analyzes each column and generates smart descriptions.</p>
        </div>
        """, unsafe_allow_html=True)
        
        st.markdown("""
        <div style="padding: 1.5rem; background: white; border-radius: 12px; border-left: 4px solid #764ba2; margin-bottom: 1rem;">
            <h4>4️⃣ Start Analyzing</h4>
            <p style="color: #6c757d;">Initialize the agent and ask questions in natural language!</p>
        </div>
        """, unsafe_allow_html=True)
    
    st.markdown("<br>", unsafe_allow_html=True)
    
    # Supported platforms
    st.markdown('<h2 class="sub-header">✅ Supported Platforms</h2>', unsafe_allow_html=True)
    
    platform_col1, platform_col2, platform_col3 = st.columns(3)
    
    with platform_col1:
        st.markdown("""
        <div style="text-align: center; padding: 2rem; background: linear-gradient(135deg, #667eea15 0%, #764ba215 100%); border-radius: 12px;">
            <div style="font-size: 3rem; margin-bottom: 1rem;">📘</div>
            <h4>Meta Ads</h4>
            <p style="color: #6c757d;">Facebook & Instagram</p>
        </div>
        """, unsafe_allow_html=True)
    
    with platform_col2:
        st.markdown("""
        <div style="text-align: center; padding: 2rem; background: linear-gradient(135deg, #667eea15 0%, #764ba215 100%); border-radius: 12px;">
            <div style="font-size: 3rem; margin-bottom: 1rem;">🔍</div>
            <h4>Google Ads</h4>
            <p style="color: #6c757d;">Search & Display</p>
        </div>
        """, unsafe_allow_html=True)
    
    with platform_col3:
        st.markdown("""
        <div style="text-align: center; padding: 2rem; background: linear-gradient(135deg, #667eea15 0%, #764ba215 100%); border-radius: 12px;">
            <div style="font-size: 3rem; margin-bottom: 1rem;">📊</div>
            <h4>Custom CSV</h4>
            <p style="color: #6c757d;">Any ad platform data</p>
        </div>
        """, unsafe_allow_html=True)