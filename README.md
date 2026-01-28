# 🚗 Car Damage Assessment AI

High-trust vehicle damage assessment system for insurance, fleet management, and automotive damage workflows. Built with explainability, auditability, and human-in-the-loop governance.

## 🎯 Features

### Core Capabilities
- **Computer Vision Damage Detection** - YOLO-compatible interface with OpenCV
- **Policy-Driven Decision Engine** - Rule-based decisions (AUTO_APPROVE / HUMAN_REVIEW / ESCALATE)
- **Explainability & Auditability** - Complete decision traces with reasoning chains
- **Human-in-the-Loop Governance** - Operator override capability on all decisions
- **Before/After Visualization** - AI-powered repair preview simulation
- **Repair Strategy Simulator** - Multiple repair options with cost/time estimates
- **Analytics Dashboard** - Comprehensive damage insights and reporting

### Decision Outcomes
- ✅ **AUTO_APPROVE** - Low-risk, well-defined cases
- 🔍 **HUMAN_REVIEW** - Moderate complexity requiring operator input
- ⚠️ **ESCALATE** - High-risk or complex cases

## 🛠️ Technology Stack

- **Frontend:** Streamlit (interactive web application)
- **Computer Vision:** OpenCV, YOLO-compatible detection
- **Decision Engine:** Rule-based agent with YAML policies
- **Visualization:** Plotly charts and graphs
- **Backend:** Python 3.8+

## 📦 Installation

### Prerequisites
- Python 3.8 or higher
- pip package manager

### Setup

1. **Clone or download the repository**

2. **Install dependencies:**
```bash
pip install -r requirements.txt
```

3. **Configure environment (optional):**
```bash
cp .env.example .env
# Edit .env with your settings
```

## 🚀 Usage

### Run the Application

```bash
streamlit run app.py
```

The application will open in your browser at `http://localhost:8501`

### Workflow

1. **Upload Image** - Upload a photo of the damaged vehicle
2. **Analyze Damage** - Click "Analyze Damage" to detect issues
3. **Review Decision** - See AI decision with complete reasoning
4. **View Insights** - Explore damage story, repair strategies, and analytics
5. **Take Action** - Follow recommended actions or override decision
6. **Generate Report** - Download comprehensive assessment report

## 📁 Project Structure

```
car-damage-assessment-ai/
├── app.py                          # Main Streamlit application
├── car_damage_detector.py          # CV detection logic
├── utils.py                        # Utility functions
├── requirements.txt                # Python dependencies
├── .env.example                    # Environment variables template
├── agentic/                        # Decision agent system
│   ├── __init__.py
│   ├── decision_agent.py           # Policy-driven decision engine
│   ├── adapters.py                 # Detection to signal conversion
│   ├── explainer.py                # Explanation generation
│   ├── strategies.py               # Repair strategy builder
│   ├── trace.py                    # Decision trace builder
│   └── vision/                     # Vision processing
│       ├── __init__.py
│       └── after_inpaint.py        # Before/after preview
├── policies/                       # YAML policy definitions
│   └── damage_assessment_policy.yaml
├── knowledge/                      # Knowledge base & SOPs
│   └── repair_procedures.md
├── models/                         # CV model files (placeholder)
├── data/                           # Sample images
│   └── sample_images/
└── outputs/                        # Detection results
    └── detected_damage/
```

## 🎨 Features in Detail

### 1. Damage Detection
- Detects 4 damage types: Scratches, Dents, Broken Parts, Paint Damage
- 3 severity levels: Light, Moderate, Severe
- Confidence scoring and area percentage calculation
- Cost estimation based on damage type and severity

### 2. Decision System
- **Rule-based logic** - No black-box AI in critical path
- **Policy evaluation** - YAML-defined decision criteria
- **Knowledge retrieval** - SOP and guidance lookup
- **Transparent reasoning** - Every decision explained

### 3. Human Governance
- Override any AI decision
- Categorized override reasons
- Complete audit trail
- Governance-first design

### 4. Visualization
- Annotated damage detection images
- Before/after repair simulation
- Damage distribution charts
- Severity analysis graphs
- Comprehensive analytics dashboard

### 5. Repair Strategies
- Standard, Premium, and Economy options
- Cost ranges and time estimates
- Detailed repair steps
- Warranty information

## ⚙️ Configuration

### Detection Parameters
- **Confidence Threshold** - Minimum detection confidence (0.1-1.0)
- **Damage Types** - Select which types to detect
- **Image Enhancement** - Optional preprocessing

### Policy Configuration
Edit `policies/damage_assessment_policy.yaml` to customize:
- Auto-approval criteria
- Human review triggers
- Escalation thresholds
- Cost limits

### Knowledge Base
Add repair procedures and guidance to `knowledge/` directory in Markdown format.

## 🔒 Safety & Compliance

### Regulated Environment Ready
- No black-box AI in critical decisions
- Full audit trail for compliance
- Human override on all decisions
- Explicit, versioned policies
- Deterministic, reproducible outcomes

### Trust & Transparency
- Decision reasoning always visible
- SOP evidence linked to outcomes
- Policy changes tracked
- Override events logged

## 📊 System Information

- **Model:** YOLOv8 Custom Trained (Demo Mode)
- **Accuracy:** 87% mAP@0.5 (simulated)
- **Classes:** 4 damage types
- **Processing:** Real-time inference

## 🧪 Demo Mode

The current implementation runs in **demo mode** with simulated detections. For production use:

1. Train a custom YOLO model on car damage dataset
2. Replace `_simulate_detections()` in `car_damage_detector.py`
3. Fine-tune severity thresholds based on real data
4. Integrate with actual ticketing/claims systems

## 🤝 Integration Points

The application provides hooks for:
- Ticketing systems (repair ticket creation)
- Notification services (email/SMS alerts)
- Workflow management (review queues)
- Document management (escalation packets)
- External pricing APIs (cost estimation)

## 📈 Future Enhancements

- [ ] API-first architecture (RESTful service)
- [ ] Production-grade CV model
- [ ] Multi-image/video ingestion
- [ ] Policy versioning & analytics
- [ ] Audit log persistence
- [ ] PDF/claims system export
- [ ] Real-time collaboration features

## 🐛 Troubleshooting

### Common Issues

**Import errors:**
```bash
pip install --upgrade -r requirements.txt
```

**Port already in use:**
```bash
streamlit run app.py --server.port 8502
```

**Image upload issues:**
- Ensure image format is JPG, JPEG, or PNG
- Check file size (< 10MB recommended)
- Verify image is not corrupted

## 📄 License

MIT License - See LICENSE file for details

## 👤 Author

Built with ❤️ for high-trust, explainable AI in automotive damage assessment

## 🙏 Acknowledgments

- Streamlit for the amazing web framework
- OpenCV for computer vision capabilities
- Plotly for interactive visualizations
- The open-source community

---

**Note:** This is a proof-of-concept system. For production deployment, ensure proper model training, security hardening, and compliance validation.
