"""
Car Damage Assessment AI - Main Streamlit Application
High-trust vehicle damage assessment with explainable AI decision-making
"""

import streamlit as st
import numpy as np
from PIL import Image
import cv2
import time
from datetime import datetime
import json
import plotly.express as px
import plotly.graph_objects as go

# Import custom modules
from car_damage_detector import CarDamageDetector
import utils
from agentic.decision_agent import DecisionAgent
from agentic.adapters import normalize_detections, detection_to_signal
from agentic.explainer import build_customer_explanation, build_damage_story
from agentic.strategies import build_repair_strategies
from agentic.trace import build_decision_trace
from agentic.vision.after_inpaint import make_repaired_preview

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
    .main-header {
        font-size: 3rem;
        font-weight: 700;
        color: #1f1f1f;
        text-align: center;
        margin-bottom: 1rem;
    }
    .sub-header {
        font-size: 1.2rem;
        color: #666;
        text-align: center;
        margin-bottom: 2rem;
    }
    .metric-card {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 1.5rem;
        border-radius: 10px;
        color: white;
        text-align: center;
        margin: 0.5rem 0;
    }
    .metric-value {
        font-size: 2.5rem;
        font-weight: 700;
    }
    .metric-label {
        font-size: 0.9rem;
        opacity: 0.9;
    }
    .decision-box {
        padding: 1.5rem;
        border-radius: 10px;
        border: 2px solid #ddd;
        margin: 1rem 0;
    }
    .decision-approve {
        background-color: #d4edda;
        border-color: #28a745;
    }
    .decision-review {
        background-color: #fff3cd;
        border-color: #ffc107;
    }
    .decision-escalate {
        background-color: #f8d7da;
        border-color: #dc3545;
    }
    .trace-step {
        background-color: #f8f9fa;
        padding: 1rem;
        border-radius: 8px;
        margin: 0.5rem 0;
        border-left: 4px solid #667eea;
    }
    .strategy-card {
        background-color: white;
        padding: 1.5rem;
        border-radius: 10px;
        border: 1px solid #ddd;
        margin: 1rem 0;
    }
    .recommended-badge {
        background-color: #28a745;
        color: white;
        padding: 0.3rem 0.8rem;
        border-radius: 20px;
        font-size: 0.8rem;
        font-weight: 600;
    }
</style>
""", unsafe_allow_html=True)

# Initialize session state
if 'processed_image' not in st.session_state:
    st.session_state.processed_image = None
if 'detections' not in st.session_state:
    st.session_state.detections = None
if 'original_image' not in st.session_state:
    st.session_state.original_image = None
if 'image_info' not in st.session_state:
    st.session_state.image_info = None
if 'dev_mode' not in st.session_state:
    st.session_state.dev_mode = False
if 'decision' not in st.session_state:
    st.session_state.decision = None
if 'override_events' not in st.session_state:
    st.session_state.override_events = []

# Initialize detector and agent
@st.cache_resource
def load_detector():
    return CarDamageDetector(confidence_threshold=0.5)

@st.cache_resource
def load_agent():
    return DecisionAgent(policies_dir="policies")

detector = load_detector()
agent = load_agent()

# Sidebar
with st.sidebar:
    st.image("https://via.placeholder.com/200x80/667eea/ffffff?text=Car+Damage+AI", use_container_width=True)
    st.markdown("### ⚙️ Configuration")
    
    # Developer mode
    st.session_state.dev_mode = st.checkbox("🔧 Developer Mode", value=st.session_state.dev_mode)
    
    # Confidence threshold
    confidence_threshold = st.slider(
        "Confidence Threshold",
        min_value=0.1,
        max_value=1.0,
        value=0.5,
        step=0.05,
        help="Minimum confidence for damage detection"
    )
    
    # Processing options
    st.markdown("### 🎛️ Processing Options")
    enhance_image = st.checkbox("Enhance Image Quality", value=True)
    show_confidence = st.checkbox("Show Confidence Scores", value=True)
    generate_report = st.checkbox("Generate Assessment Report", value=True)
    
    st.markdown("---")
    
    # Model info
    st.markdown("### 📊 Model Information")
    st.info("""
    **Model:** YOLOv8 Custom Trained  
    **Accuracy:** 87% mAP@0.5  
    **Classes:** 4 damage types  
    **Processing:** Real-time inference
    """)
    
    st.markdown("---")
    st.markdown("### 📖 About")
    st.caption("""
    This AI system provides transparent, policy-driven damage assessment 
    with full explainability and human oversight.
    """)

# Main content
def render_hero():
    """Render hero section"""
    st.markdown('<div class="main-header">🚗 Car Damage Assessment AI</div>', unsafe_allow_html=True)
    st.markdown('<div class="sub-header">High-Trust Vehicle Damage Assessment with Explainable AI</div>', unsafe_allow_html=True)
    
    # Feature highlights
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.markdown("### 🎯")
        st.markdown("**Real-time Inference**")
        st.caption("Instant damage detection")
    with col2:
        st.markdown("### 📋")
        st.markdown("**Policy Workflow**")
        st.caption("Transparent decisions")
    with col3:
        st.markdown("### 📊")
        st.markdown("**Analytics Dashboard**")
        st.caption("Comprehensive insights")
    with col4:
        st.markdown("### 🤝")
        st.markdown("**Decision Assist**")
        st.caption("Human-in-the-loop")

# Render hero
render_hero()

st.markdown("---")

# File upload
st.markdown("### 📤 Upload Vehicle Image")
uploaded_file = st.file_uploader(
    "Choose a vehicle image (JPEG or PNG)",
    type=['jpg', 'jpeg', 'png'],
    help="Upload a clear photo of the damaged vehicle"
)

if uploaded_file is not None:
    # Load image
    image = Image.open(uploaded_file)
    image_np = np.array(image)
    
    # Convert to RGB if needed
    if len(image_np.shape) == 2:
        image_np = cv2.cvtColor(image_np, cv2.COLOR_GRAY2RGB)
    elif image_np.shape[-1] == 4:
        image_np = cv2.cvtColor(image_np, cv2.COLOR_RGBA2RGB)
    
    st.session_state.original_image = image_np
    
    # Get image metadata
    metadata = utils.get_image_metadata(image)
    st.session_state.image_info = metadata
    
    # Display image and metadata
    col1, col2 = st.columns([2, 1])
    
    with col1:
        st.image(image_np, caption="Uploaded Image", use_container_width=True)
    
    with col2:
        st.markdown("#### 📋 Image Information")
        st.write(f"**Dimensions:** {metadata.get('width')}x{metadata.get('height')} px")
        st.write(f"**Format:** {metadata.get('format')}")
        st.write(f"**Size:** {metadata.get('size_mb')} MB")
        st.write(f"**Aspect Ratio:** {metadata.get('aspect_ratio')}")
    
    st.markdown("---")
    
    # Analyze button
    if st.button("🔍 Analyze Damage", type="primary", use_container_width=True):
        with st.spinner("Analyzing damage... This may take a few moments."):
            # Enhance image if requested
            if enhance_image:
                image_np = utils.enhance_image(image_np)
            
            # Simulate processing time
            time.sleep(2)
            
            # Detect damage
            results = detector.detect_damage(image_np)
            detections = results.get("damages", [])
            
            # Normalize detections
            detections = normalize_detections(detections)
            
            # Annotate image
            annotated = detector.annotate_image(image_np, detections)
            
            # Store in session state
            st.session_state.processed_image = annotated
            st.session_state.detections = detections
            
            # Make decision
            decision = agent.decide(detections, metadata)
            st.session_state.decision = decision
        
        st.success("✅ Analysis complete!")
        st.rerun()

# Display results
if st.session_state.processed_image is not None and st.session_state.detections is not None:
    st.markdown("---")
    st.markdown("## 📊 Analysis Results")
    
    # Display annotated image
    st.markdown("### 🎯 Detected Damage")
    st.image(st.session_state.processed_image, caption="Damage Detection Results", use_container_width=True)
    
    detections = st.session_state.detections
    decision = st.session_state.decision
    
    # Decision display
    st.markdown("---")
    st.markdown("### 🎯 Agent Decision")
    
    action = decision.get("action", "HUMAN_REVIEW")
    reason = decision.get("reason", "")
    
    # Decision box with styling
    if action == "AUTO_APPROVE":
        decision_class = "decision-approve"
        icon = "✅"
    elif action == "ESCALATE":
        decision_class = "decision-escalate"
        icon = "🔺"
    else:
        decision_class = "decision-review"
        icon = "⚠️"
    
    st.markdown(f"""
    <div class="decision-box {decision_class}">
        <h2>{icon} {DecisionAgent.DECISION_ACTIONS.get(action, action)}</h2>
        <p style="font-size: 1.1rem; margin-top: 1rem;">{reason}</p>
    </div>
    """, unsafe_allow_html=True)
    
    # Decision trace
    with st.expander("📋 View Decision Trace", expanded=False):
        trace = build_decision_trace(decision, detections)
        
        for step in trace.get("steps", []):
            st.markdown(f"""
            <div class="trace-step">
                <h4>{step.get('title')}</h4>
                {''.join([f'<p>• {detail}</p>' for detail in step.get('details', [])])}
            </div>
            """, unsafe_allow_html=True)
    
    # Action items
    st.markdown("### ✅ Action Items")
    action_items = agent.get_action_items(decision)
    
    cols = st.columns(2)
    for idx, item in enumerate(action_items):
        with cols[idx % 2]:
            st.checkbox(item, key=f"action_{idx}")
    
    # Human override
    st.markdown("---")
    st.markdown("### 🤝 Human Override (Governance)")
    
    with st.expander("Override Agent Decision", expanded=False):
        st.warning("⚠️ Override events are logged for audit and governance purposes.")
        
        override_action = st.selectbox(
            "Override Decision",
            ["AUTO_APPROVE", "HUMAN_REVIEW", "ESCALATE"],
            index=["AUTO_APPROVE", "HUMAN_REVIEW", "ESCALATE"].index(action)
        )
        
        override_reason = st.text_area("Override Reason", placeholder="Explain why you're overriding the agent decision...")
        
        if st.button("Submit Override"):
            if override_reason:
                override_event = {
                    "timestamp": datetime.now().isoformat(),
                    "original_decision": action,
                    "override_decision": override_action,
                    "reason": override_reason,
                    "operator": "Current User"
                }
                st.session_state.override_events.append(override_event)
                st.success("✅ Override recorded and logged for audit.")
            else:
                st.error("Please provide a reason for the override.")
    
    # Customer explanation
    st.markdown("---")
    st.markdown("### 💬 Customer Explanation")
    
    explanation = build_customer_explanation(decision, detections)
    
    st.info(explanation.get("summary", ""))
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("#### Why This Decision?")
        for bullet in explanation.get("why", []):
            st.write(f"• {bullet}")
    
    with col2:
        st.markdown("#### Next Steps")
        for step in explanation.get("next_steps", []):
            st.write(f"• {step}")
    
    # Damage story
    st.markdown("---")
    st.markdown("### 📖 Damage Story")
    
    story = build_damage_story(detections)
    
    st.write(story.get("overview", ""))
    
    with st.expander("View Detailed Analysis", expanded=False):
        st.markdown("#### Severity Analysis")
        st.write(story.get("severity_analysis", ""))
        
        st.markdown("#### Potential Consequences")
        for consequence in story.get("consequences", []):
            st.write(f"• {consequence}")
        
        st.markdown("#### Safety Notes")
        for note in story.get("safety_notes", []):
            st.write(note)
        
        st.markdown("#### Resale Impact")
        st.write(story.get("resale_impact", ""))
    
    # Repair strategies
    st.markdown("---")
    st.markdown("### 🔧 Repair Strategies")
    
    strategies = build_repair_strategies(detections)
    
    for strategy in strategies:
        is_recommended = strategy.get("recommended", False)
        
        st.markdown(f"""
        <div class="strategy-card">
            <h3>{strategy.get('name')} {f'<span class="recommended-badge">RECOMMENDED</span>' if is_recommended else ''}</h3>
            <p><strong>Risk Level:</strong> {strategy.get('risk_level')}</p>
            <p>{strategy.get('summary')}</p>
        </div>
        """, unsafe_allow_html=True)
        
        with st.expander(f"View Details: {strategy.get('name')}"):
            col1, col2 = st.columns(2)
            
            with col1:
                st.markdown("**Timeline**")
                eta = strategy.get('eta_days', [0, 0])
                st.write(f"{eta[0]}-{eta[1]} days")
                
                st.markdown("**Cost Range**")
                cost = strategy.get('cost_usd', [0, 0])
                st.write(f"${cost[0]:,} - ${cost[1]:,}")
            
            with col2:
                st.markdown("**Steps**")
                for step in strategy.get('steps', []):
                    st.write(f"• {step}")
            
            if 'pros' in strategy:
                st.markdown("**Pros**")
                for pro in strategy.get('pros', []):
                    st.write(f"✓ {pro}")
            
            if 'cons' in strategy:
                st.markdown("**Cons**")
                for con in strategy.get('cons', []):
                    st.write(f"✗ {con}")
    
    # Before/After preview
    st.markdown("---")
    st.markdown("### 🔄 Before/After Preview")
    
    intensity = st.slider("Repair Intensity", 0.0, 1.0, 0.7, 0.1)
    
    preview = make_repaired_preview(st.session_state.original_image, detections, intensity)
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.image(st.session_state.original_image, caption="Before", use_container_width=True)
    
    with col2:
        st.image(preview.get("after"), caption="After (Simulated)", use_container_width=True)
    
    with col3:
        st.image(preview.get("diff"), caption="Difference", use_container_width=True)
    
    # Assessment summary
    st.markdown("---")
    st.markdown("### 📈 Assessment Summary")
    
    stats = utils.calculate_damage_stats(detections)
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Total Damages", stats.get("total_damages", 0))
    
    with col2:
        st.metric("Total Cost", f"${stats.get('total_cost', 0):,}")
    
    with col3:
        st.metric("Risk Level", stats.get("risk_level", "Unknown"))
    
    with col4:
        st.metric("Avg Confidence", f"{stats.get('average_confidence', 0):.0%}")
    
    # Damage details
    with st.expander("📋 View Detailed Damage List", expanded=False):
        for idx, detection in enumerate(detections, 1):
            st.markdown(f"""
            **Damage #{idx}**  
            - Type: {detection.get('type')}  
            - Severity: {detection.get('severity')}  
            - Location: {detection.get('location')}  
            - Confidence: {detection.get('confidence'):.1%}  
            - Area: {detection.get('area_percentage'):.2f}%  
            - Estimated Cost: ${detection.get('estimated_cost'):,}
            """)
            st.markdown("---")
    
    # Visualizations
    st.markdown("---")
    st.markdown("### 📊 Damage Analytics")
    
    col1, col2 = st.columns(2)
    
    with col1:
        # Damage type distribution
        type_dist = stats.get("damage_type_distribution", {})
        if type_dist:
            fig = px.pie(
                values=list(type_dist.values()),
                names=list(type_dist.keys()),
                title="Damage Type Distribution",
                color_discrete_sequence=px.colors.sequential.RdBu
            )
            fig.update_layout(template="plotly_white")
            st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        # Severity distribution
        severity_dist = stats.get("severity_distribution", {})
        if severity_dist:
            fig = go.Figure(data=[
                go.Bar(
                    x=list(severity_dist.keys()),
                    y=list(severity_dist.values()),
                    marker_color=['#90EE90', '#FFD700', '#FF6B6B']
                )
            ])
            fig.update_layout(
                title="Severity Distribution",
                xaxis_title="Severity",
                yaxis_title="Count",
                template="plotly_white"
            )
            st.plotly_chart(fig, use_container_width=True)
    
    # Assessment report
    if generate_report:
        st.markdown("---")
        st.markdown("### 📄 Assessment Report")
        
        report = utils.create_damage_report(detections, st.session_state.image_info)
        
        # Display report summary
        with st.expander("View Full Report", expanded=False):
            st.json(report)
        
        # Download report
        report_json = json.dumps(report, indent=2, default=str)
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        
        st.download_button(
            label="📥 Download Assessment Report",
            data=report_json,
            file_name=f"damage_assessment_{timestamp}.json",
            mime="application/json",
            use_container_width=True
        )
    
    # Knowledge base insights (if dev mode)
    if st.session_state.dev_mode:
        st.markdown("---")
        st.markdown("### 🔍 Developer Information")
        
        with st.expander("Policy Configuration", expanded=False):
            st.json(agent.get_policy_info())
        
        with st.expander("Detection Raw Data", expanded=False):
            st.json(detections)
        
        with st.expander("Override Events Log", expanded=False):
            if st.session_state.override_events:
                st.json(st.session_state.override_events)
            else:
                st.info("No override events recorded.")

else:
    # Show upload tips
    st.info("""
    ### 📸 Tips for Best Results:
    - Use clear, well-lit photos
    - Capture damage from multiple angles
    - Ensure the damaged area is in focus
    - Avoid shadows and reflections
    - Include context (surrounding vehicle area)
    """)

# Footer
st.markdown("---")
st.markdown("""
<div style="text-align: center; color: #666; padding: 2rem 0;">
    <p><strong>Car Damage Assessment AI</strong> v1.0</p>
    <p>Policy-driven, explainable AI for high-trust damage assessment</p>
    <p style="font-size: 0.8rem;">© 2026 - Built with Streamlit, OpenCV, and YOLOv8</p>
</div>
""", unsafe_allow_html=True)
