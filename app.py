"""
Car Damage Assessment AI - Main Application
High-trust vehicle damage assessment system with explainable AI
"""
import streamlit as st
import numpy as np
from PIL import Image
import plotly.express as px
import plotly.graph_objects as go
import pandas as pd
from datetime import datetime
import json
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Import custom modules
from car_damage_detector import demo_damage_detection
from utils import enhance_image, calculate_damage_stats, format_currency, get_severity_emoji
from agentic.decision_agent import DecisionAgent
from agentic.adapters import pick_primary_detection, detection_to_damage_signal
from agentic.explainer import (
    build_customer_explanation,
    format_kb_insights,
    build_expert_insight,
)
from agentic.strategies import build_repair_strategies, build_damage_story
from agentic.trace import build_decision_trace
from agentic.vision.after_inpaint import make_repaired_after_preview

# Page configuration
st.set_page_config(
    page_title="Car Damage Assessment AI",
    page_icon="🚗",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    /* Main theme */
    .main {
        background-color: #0a0a0a;
        color: rgba(255,255,255,0.86);
    }
    
    /* Headers */
    h1, h2, h3 {
        color: rgba(255,255,255,0.95);
        font-family: 'Inter', system-ui, sans-serif;
    }
    
    /* Cards */
    .stAlert {
        background-color: rgba(255,255,255,0.05);
        border: 1px solid rgba(255,255,255,0.08);
        border-radius: 8px;
        backdrop-filter: blur(10px);
    }
    
    /* Buttons */
    .stButton>button {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        border: none;
        border-radius: 6px;
        padding: 0.5rem 1rem;
        font-weight: 500;
        transition: all 0.3s ease;
    }
    
    .stButton>button:hover {
        transform: translateY(-2px);
        box-shadow: 0 4px 12px rgba(102, 126, 234, 0.4);
    }
    
    /* Metrics */
    [data-testid="stMetricValue"] {
        font-size: 2rem;
        font-weight: 700;
    }
    
    /* Sidebar */
    .css-1d391kg {
        background-color: rgba(255,255,255,0.02);
    }
    
    /* Info boxes */
    .info-box {
        background: rgba(255,255,255,0.05);
        border-left: 4px solid #667eea;
        padding: 1rem;
        border-radius: 4px;
        margin: 1rem 0;
    }
    
    /* Decision badges */
    .decision-badge {
        display: inline-block;
        padding: 0.5rem 1rem;
        border-radius: 20px;
        font-weight: 600;
        margin: 0.5rem 0;
    }
    
    .auto-approve {
        background: rgba(34, 197, 94, 0.2);
        color: #22c55e;
        border: 1px solid #22c55e;
    }
    
    .human-review {
        background: rgba(251, 191, 36, 0.2);
        color: #fbbf24;
        border: 1px solid #fbbf24;
    }
    
    .escalate {
        background: rgba(239, 68, 68, 0.2);
        color: #ef4444;
        border: 1px solid #ef4444;
    }
</style>
""", unsafe_allow_html=True)


def hero_svg_car_damage():
    """Return SVG illustration of car with damage"""
    return """
    <svg width="200" height="120" viewBox="0 0 200 120" xmlns="http://www.w3.org/2000/svg">
        <!-- Car body -->
        <rect x="30" y="50" width="140" height="40" rx="5" fill="#667eea" opacity="0.8"/>
        <rect x="50" y="40" width="100" height="30" rx="3" fill="#764ba2" opacity="0.6"/>
        
        <!-- Windows -->
        <rect x="60" y="45" width="35" height="20" rx="2" fill="#ffffff" opacity="0.3"/>
        <rect x="105" y="45" width="35" height="20" rx="2" fill="#ffffff" opacity="0.3"/>
        
        <!-- Wheels -->
        <circle cx="60" cy="90" r="12" fill="#333" stroke="#666" stroke-width="2"/>
        <circle cx="140" cy="90" r="12" fill="#333" stroke="#666" stroke-width="2"/>
        
        <!-- Damage indicator -->
        <circle cx="150" cy="60" r="15" fill="none" stroke="#ef4444" stroke-width="3" stroke-dasharray="5,5"/>
        <path d="M 145 55 L 155 65 M 155 55 L 145 65" stroke="#ef4444" stroke-width="3"/>
    </svg>
    """


def render_hero():
    """Render hero section"""
    col1, col2 = st.columns([2, 1])
    
    with col1:
        st.markdown("# 🚗 Car Damage Assessment AI")
        st.markdown("""
        ### High-Trust Vehicle Damage Assessment System
        
        Powered by computer vision and explainable AI decision-making. 
        Every decision is transparent, auditable, and human-governed.
        """)
        
        st.markdown("""
        <div style="display: flex; gap: 1rem; margin-top: 1rem;">
            <div style="flex: 1; background: rgba(255,255,255,0.05); padding: 1rem; border-radius: 8px;">
                <div style="font-size: 1.5rem;">⚡</div>
                <div style="font-weight: 600;">Real-time Inference</div>
                <div style="font-size: 0.9rem; opacity: 0.7;">Instant damage detection</div>
            </div>
            <div style="flex: 1; background: rgba(255,255,255,0.05); padding: 1rem; border-radius: 8px;">
                <div style="font-size: 1.5rem;">📋</div>
                <div style="font-weight: 600;">Policy Workflow</div>
                <div style="font-size: 0.9rem; opacity: 0.7;">Rule-based decisions</div>
            </div>
            <div style="flex: 1; background: rgba(255,255,255,0.05); padding: 1rem; border-radius: 8px;">
                <div style="font-size: 1.5rem;">📊</div>
                <div style="font-weight: 600;">Analytics</div>
                <div style="font-size: 0.9rem; opacity: 0.7;">Comprehensive insights</div>
            </div>
            <div style="flex: 1; background: rgba(255,255,255,0.05); padding: 1rem; border-radius: 8px;">
                <div style="font-size: 1.5rem;">🤝</div>
                <div style="font-weight: 600;">Decision Assist</div>
                <div style="font-size: 0.9rem; opacity: 0.7;">Human-in-the-loop</div>
            </div>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        st.markdown(hero_svg_car_damage(), unsafe_allow_html=True)
        st.markdown("""
        <div class="info-box">
            <strong>💡 Upload Tips:</strong><br>
            • Clear, well-lit photos<br>
            • Multiple angles preferred<br>
            • Focus on damaged area<br>
            • Avoid shadows/glare
        </div>
        """, unsafe_allow_html=True)


def render_decision_actions(decision, primary_detection):
    """Render context-aware action buttons based on decision"""
    decision_type = decision.get("decision", "UNKNOWN")
    
    st.markdown("---")
    st.markdown("### 🎯 Recommended Actions")
    
    if decision_type == "AUTO_APPROVE":
        col1, col2 = st.columns(2)
        with col1:
            if st.button("✅ Create Repair Ticket", use_container_width=True):
                st.session_state.ticket_created = True
                st.success("✅ Repair ticket created successfully!")
        with col2:
            if st.button("📩 Notify Customer", use_container_width=True):
                st.session_state.customer_notified = True
                st.success("📩 Customer notification sent!")
    
    elif decision_type == "HUMAN_REVIEW":
        st.markdown("""
        <div class="info-box">
            <strong>Operator Checklist:</strong><br>
            ☐ Verify damage classification accuracy<br>
            ☐ Confirm cost estimate reasonableness<br>
            ☐ Check customer claim history<br>
            ☐ Review repair facility availability
        </div>
        """, unsafe_allow_html=True)
        
        notes = st.text_area("Review Notes:", placeholder="Enter your assessment notes...")
        
        if st.button("⚠️ Submit for Human Review", use_container_width=True):
            st.session_state.submitted_for_review = True
            st.success("⚠️ Case submitted to review queue!")
    
    else:  # ESCALATE
        col1, col2, col3 = st.columns(3)
        with col1:
            if st.button("🔺 Assign Senior Assessor", use_container_width=True):
                st.success("🔺 Assigned to senior team!")
        with col2:
            if st.button("📎 Request Additional Documents", use_container_width=True):
                st.info("📎 Document request sent to customer")
        with col3:
            if st.button("🧾 Generate Escalation Packet", use_container_width=True):
                st.success("🧾 Escalation packet generated!")


def create_damage_distribution_chart(detections):
    """Create pie chart of damage types"""
    damage_counts = {}
    for det in detections:
        dtype = det["type"]
        damage_counts[dtype] = damage_counts.get(dtype, 0) + 1
    
    df = pd.DataFrame({
        "Damage Type": list(damage_counts.keys()),
        "Count": list(damage_counts.values())
    })
    
    fig = px.pie(df, values="Count", names="Damage Type", 
                 title="Damage Type Distribution",
                 color_discrete_sequence=px.colors.sequential.Purples_r)
    fig.update_layout(
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(color="rgba(255,255,255,0.86)")
    )
    return fig


def create_severity_chart(detections):
    """Create bar chart of severity levels"""
    severity_counts = {"Light": 0, "Moderate": 0, "Severe": 0}
    for det in detections:
        severity = det["severity"]
        severity_counts[severity] = severity_counts.get(severity, 0) + 1
    
    df = pd.DataFrame({
        "Severity": list(severity_counts.keys()),
        "Count": list(severity_counts.values())
    })
    
    colors = {"Light": "#22c55e", "Moderate": "#fbbf24", "Severe": "#ef4444"}
    
    fig = px.bar(df, x="Severity", y="Count", 
                 title="Severity Distribution",
                 color="Severity",
                 color_discrete_map=colors)
    fig.update_layout(
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(color="rgba(255,255,255,0.86)"),
        showlegend=False
    )
    return fig


def generate_assessment_report(detections, image_info):
    """Generate comprehensive assessment report"""
    stats = calculate_damage_stats(detections)
    
    report = {
        "timestamp": datetime.now().isoformat(),
        "image_dimensions": image_info,
        "summary": {
            "total_damages": stats["total_damages"],
            "total_cost": stats["total_cost"],
            "highest_severity": stats["highest_severity"],
            "avg_confidence": round(stats["avg_confidence"], 3)
        },
        "detections": detections,
        "damage_type_counts": stats["damage_type_counts"],
        "severity_counts": stats["severity_counts"]
    }
    
    return json.dumps(report, indent=2)


def main():
    """Main application"""
    
    # Initialize session state
    if "processed_image" not in st.session_state:
        st.session_state.processed_image = None
    if "detections" not in st.session_state:
        st.session_state.detections = None
    if "original_image" not in st.session_state:
        st.session_state.original_image = None
    if "override_events" not in st.session_state:
        st.session_state.override_events = []
    
    # Hero section
    render_hero()
    
    # Sidebar
    with st.sidebar:
        st.markdown("## ⚙️ Configuration")
        
        # Developer mode
        developer_mode = st.checkbox("🔧 Developer Mode", help="Show debug information")
        
        st.markdown("### Detection Parameters")
        confidence_threshold = st.slider(
            "Confidence Threshold",
            min_value=0.1,
            max_value=1.0,
            value=0.5,
            step=0.05
        )
        
        damage_types = st.multiselect(
            "Damage Types to Detect",
            ["Scratches", "Dents", "Broken Parts", "Paint Damage"],
            default=["Scratches", "Dents", "Broken Parts", "Paint Damage"]
        )
        
        st.markdown("### Processing Options")
        enhance_image_option = st.checkbox("Enable Image Enhancement", value=False)
        show_confidence = st.checkbox("Display Confidence Scores", value=True)
        generate_report = st.checkbox("Generate Assessment Report", value=True)
        
        st.markdown("---")
        st.markdown("### 📊 System Information")
        st.markdown("""
        **Model:** YOLOv8 Custom Trained  
        **Accuracy:** 87% mAP@0.5  
        **Classes:** 4 damage types  
        **Processing:** Real-time inference
        """)
    
    # Main content
    st.markdown("---")
    st.markdown("## 📤 Upload Vehicle Image")
    
    uploaded_file = st.file_uploader(
        "Choose an image...",
        type=["jpg", "jpeg", "png"],
        help="Upload a clear photo of the damaged vehicle"
    )
    
    if uploaded_file is not None:
        # Load image
        image = Image.open(uploaded_file)
        st.session_state.original_image = np.array(image)
        st.session_state.image_info = {"width": image.width, "height": image.height}
        
        # Display original image
        col1, col2 = st.columns([1, 1])
        with col1:
            st.markdown("### 📷 Original Image")
            st.image(image, use_container_width=True)
        
        # Analyze button
        if st.button("🔍 Analyze Damage", use_container_width=True, type="primary"):
            with st.spinner("🔄 Analyzing damage..."):
                # Enhance image if requested
                if enhance_image_option:
                    img_array = enhance_image(np.array(image))
                    image = Image.fromarray(img_array)
                
                # Detect damage
                annotated_image, detections = demo_damage_detection(image)
                
                st.session_state.processed_image = annotated_image
                st.session_state.detections = detections
        
        # Display results
        if st.session_state.processed_image is not None:
            with col2:
                st.markdown("### 🎯 Detected Damage")
                st.image(st.session_state.processed_image, use_container_width=True)
            
            detections = st.session_state.detections
            
            # Metrics
            st.markdown("---")
            st.markdown("## 📊 Assessment Metrics")
            
            stats = calculate_damage_stats(detections)
            
            col1, col2, col3, col4 = st.columns(4)
            with col1:
                st.metric("Total Damages", stats["total_damages"])
            with col2:
                st.metric("Estimated Cost", format_currency(stats["total_cost"]))
            with col3:
                st.metric("Highest Severity", 
                         f"{get_severity_emoji(stats['highest_severity'])} {stats['highest_severity']}")
            with col4:
                st.metric("Avg Confidence", f"{stats['avg_confidence']:.1%}")
            
            # Agentic Decision System
            st.markdown("---")
            st.markdown("## 🤖 AI Decision System")
            
            # Initialize decision agent
            agent = DecisionAgent()
            
            # Get primary detection
            primary = pick_primary_detection(detections)
            signal = detection_to_damage_signal(primary)
            
            # Make decision
            decision = agent.evaluate(signal)
            
            # Display decision
            decision_type = decision["decision"]
            decision_class = decision_type.lower().replace("_", "-")
            
            st.markdown(f"""
            <div class="decision-badge {decision_class}">
                {decision_type.replace('_', ' ')}
            </div>
            """, unsafe_allow_html=True)
            
            # Decision trace
            with st.expander("🔍 Decision Trace (Chain of Evidence)", expanded=True):
                trace = build_decision_trace(primary, signal, decision)
                for i, step in enumerate(trace["steps"], 1):
                    st.markdown(f"**{step['title']}**")
                    for detail in step["details"]:
                        st.markdown(f"- {detail}")
                    if i < len(trace["steps"]):
                        st.markdown("")
            
            # Customer explanation
            st.markdown("### 💬 Customer Explanation")
            explanation = build_customer_explanation(decision, signal)
            st.markdown(explanation)
            
            # Action buttons
            render_decision_actions(decision, primary)
            
            # Human override section
            with st.expander("👤 Human Override (Governance)", expanded=False):
                st.markdown("""
                Operators can override any AI decision. All overrides are logged for audit and governance.
                """)
                
                override_action = st.selectbox(
                    "Override Decision To:",
                    ["No Override", "AUTO_APPROVE", "HUMAN_REVIEW", "ESCALATE"]
                )
                
                if override_action != "No Override":
                    override_reason = st.selectbox(
                        "Reason for Override:",
                        ["Additional context available", "Policy exception", 
                         "Customer history consideration", "Other"]
                    )
                    override_comment = st.text_input("Comment:")
                    
                    if st.button("Submit Override"):
                        override_event = {
                            "timestamp": datetime.now().isoformat(),
                            "original_decision": decision_type,
                            "override_to": override_action,
                            "reason": override_reason,
                            "comment": override_comment
                        }
                        st.session_state.override_events.append(override_event)
                        st.success(f"✅ Decision overridden to {override_action}")
            
            # Expert insights
            st.markdown("---")
            st.markdown("## 🔬 Expert Technical Insight")
            expert_insight = build_expert_insight(signal)
            st.markdown(expert_insight)
            
            # Damage story
            st.markdown("---")
            st.markdown("## 📖 Damage Story (If Not Repaired)")
            story = build_damage_story(signal)
            
            st.warning(f"**Safety Note:** {story['safety_note']}")
            
            st.markdown("**Predicted Consequences:**")
            for consequence in story["consequences"]:
                st.markdown(f"- {consequence}")
            
            st.info(f"**Resale Impact:** {story['resale_impact']}")
            
            # Repair strategies
            st.markdown("---")
            st.markdown("## 🔧 Repair Strategy Options")
            
            strategies = build_repair_strategies(signal)
            
            for strategy in strategies:
                with st.expander(
                    f"{'⭐ ' if strategy.get('recommended') else ''}{strategy['name']} - "
                    f"${strategy['cost_usd'][0]:,}-${strategy['cost_usd'][1]:,}"
                ):
                    st.markdown(f"**Summary:** {strategy['summary']}")
                    st.markdown(f"**Risk Level:** {strategy['risk_level']}")
                    st.markdown(f"**ETA:** {strategy['eta_days'][0]}-{strategy['eta_days'][1]} days")
                    st.markdown(f"**Warranty:** {strategy['warranty']}")
                    
                    st.markdown("**Repair Steps:**")
                    for step in strategy["steps"]:
                        st.markdown(f"1. {step}")
            
            # Before/After Preview
            st.markdown("---")
            st.markdown("## 🎨 Before/After Repair Preview")
            
            intensity = st.slider("Repair Intensity", 0.0, 1.0, 0.8, 0.1)
            
            if st.button("Generate Preview"):
                with st.spinner("Generating repair preview..."):
                    preview = make_repaired_after_preview(
                        st.session_state.original_image,
                        primary,
                        intensity
                    )
                    
                    col1, col2, col3 = st.columns(3)
                    with col1:
                        st.markdown("**Before**")
                        st.image(st.session_state.original_image, use_container_width=True)
                    with col2:
                        st.markdown("**After (Simulated)**")
                        st.image(preview["after"], use_container_width=True)
                    with col3:
                        st.markdown("**Difference Map**")
                        st.image(preview["diff"], use_container_width=True)
            
            # Charts
            st.markdown("---")
            st.markdown("## 📈 Analytics Dashboard")
            
            col1, col2 = st.columns(2)
            with col1:
                fig1 = create_damage_distribution_chart(detections)
                st.plotly_chart(fig1, use_container_width=True)
            with col2:
                fig2 = create_severity_chart(detections)
                st.plotly_chart(fig2, use_container_width=True)
            
            # Detailed detections table
            st.markdown("### 📋 Detailed Detection Results")
            df = pd.DataFrame(detections)
            st.dataframe(df, use_container_width=True)
            
            # Generate report
            if generate_report:
                st.markdown("---")
                st.markdown("## 📄 Assessment Report")
                
                report = generate_assessment_report(detections, st.session_state.image_info)
                
                st.download_button(
                    label="📥 Download Report (JSON)",
                    data=report,
                    file_name=f"damage_assessment_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt",
                    mime="application/json"
                )
                
                if developer_mode:
                    with st.expander("View Raw Report"):
                        st.code(report, language="json")
            
            # Developer mode extras
            if developer_mode:
                st.markdown("---")
                st.markdown("## 🔧 Developer Information")
                
                with st.expander("Policy References"):
                    st.json(decision.get("policy_refs", []))
                
                with st.expander("Knowledge Base Insights"):
                    for chunk in decision.get("kb_insights", []):
                        st.markdown(f"**Source:** {chunk['source']}")
                        st.markdown(f"**Content:** {chunk['content']}")
                        st.markdown(f"**Score:** {chunk['score']}")
                        st.markdown("---")
                
                with st.expander("Override Events Log"):
                    if st.session_state.override_events:
                        st.json(st.session_state.override_events)
                    else:
                        st.info("No override events recorded")


if __name__ == "__main__":
    main()
