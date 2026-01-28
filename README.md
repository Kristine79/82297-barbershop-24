# 🚗 Car Damage Assessment AI

High-trust vehicle damage assessment system with explainable AI decision-making, policy-driven workflows, and human-in-the-loop governance.

![Version](https://img.shields.io/badge/version-1.0.0-blue)
![Python](https://img.shields.io/badge/python-3.8+-green)
![License](https://img.shields.io/badge/license-MIT-orange)

## 📋 Overview

This is a **production-ready proof of concept** for automated car damage assessment that combines:

- **Computer Vision** - YOLOv8-based damage detection
- **Policy-Driven Decisions** - Transparent, auditable decision logic
- **Explainable AI** - Complete reasoning traces for every decision
- **Human Governance** - Override capability with full audit trail
- **Optional LLM** - Guidance only, never for critical decisions

## 🎯 Key Features

### 1. **Intelligent Damage Detection**
- Multi-type damage classification (scratches, dents, broken parts, paint damage)
- Severity assessment (light, moderate, severe)
- Confidence scoring and area calculation
- Cost estimation based on damage type and severity

### 2. **Three-Tier Decision System**
- ✅ **AUTO_APPROVE** - Low-risk cases with clear criteria
- ⚠️ **HUMAN_REVIEW** - Moderate complexity requiring operator input
- 🔺 **ESCALATE** - High-risk or complex cases for specialists

### 3. **Complete Transparency**
- Decision trace showing full reasoning chain
- Policy references for every decision
- SOP evidence and documentation
- Audit logging for compliance

### 4. **Human-in-the-Loop**
- Operator override on any decision
- Override events treated as governance data
- Full audit trail of interventions
- Human authority never bypassed

### 5. **Comprehensive Reporting**
- Before/after damage visualization
- Repair strategy recommendations
- Cost breakdown and analytics
- Exportable assessment reports

## 🏗️ Architecture

```
┌─────────────────┐
│  Vehicle Image  │
└────────┬────────┘
         │
         ▼
┌─────────────────────────┐
│  CV Detection (YOLO)    │
│  - Damage localization  │
│  - Type classification  │
│  - Severity assessment  │
└────────┬────────────────┘
         │
         ▼
┌─────────────────────────┐
│  Decision Agent         │
│  - Policy evaluation    │
│  - Risk assessment      │
│  - Decision trace       │
└────────┬────────────────┘
         │
         ▼
┌─────────────────────────┐
│  Decision Output        │
│  AUTO_APPROVE / REVIEW  │
│  / ESCALATE             │
└────────┬────────────────┘
         │
         ▼
┌─────────────────────────┐
│  Human Override         │
│  (Optional, Auditable)  │
└────────┬────────────────┘
         │
         ▼
┌─────────────────────────┐
│  Report Generation      │
│  & Export               │
└─────────────────────────┘
```

## 🚀 Quick Start

### Prerequisites

- Python 3.8 or higher
- pip package manager
- (Optional) CUDA-capable GPU for faster inference

### Installation

1. **Clone the repository**
```bash
git clone <repository-url>
cd Car-Damage-Assessment-AI
```

2. **Create virtual environment**
```bash
python -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
```

3. **Install dependencies**
```bash
pip install -r requirements.txt
```

4. **Configure environment** (optional)
```bash
cp .env.example .env
# Edit .env with your configuration
```

### Running the Application

**Local Development:**
```bash
streamlit run app.py
```

The application will open in your browser at `http://localhost:8501`

**Docker (Alternative):**
```bash
# Build image
docker build -t car-damage-ai:latest .

# Run container
docker run -p 8501:8501 car-damage-ai:latest
```

## 📁 Project Structure

```
Car-Damage-Assessment-AI/
├── app.py                          # Main Streamlit application
├── car_damage_detector.py          # CV detection logic
├── utils.py                        # Utility functions
├── requirements.txt                # Python dependencies
├── .env.example                    # Environment configuration template
├── README.md                       # This file
│
├── agentic/                        # Decision agent system
│   ├── __init__.py
│   ├── decision_agent.py           # Policy-driven decision logic
│   ├── adapters.py                 # Data normalization
│   ├── explainer.py                # Customer explanations
│   ├── strategies.py               # Repair strategies
│   ├── trace.py                    # Decision tracing
│   └── vision/                     # Vision utilities
│       ├── __init__.py
│       └── after_inpaint.py        # Before/after preview
│
├── policies/                       # Policy definitions
│   └── assessment_policy.yaml      # Decision policies
│
├── knowledge/                      # Knowledge base
│   └── repair_guide.md             # SOPs and guidelines
│
├── data/                           # Data directory
│   └── sample_images/              # Sample test images
│
├── outputs/                        # Output directory
│   └── detected_damage/            # Detection results
│
└── models/                         # Model files
    └── (place custom models here)
```

## 🎮 Usage Guide

### 1. **Upload Image**
- Click "Browse files" or drag & drop
- Supported formats: JPEG, PNG
- Maximum size: 50MB
- Recommended: Clear, well-lit photos

### 2. **Configure Settings** (Sidebar)
- Adjust confidence threshold
- Enable/disable image enhancement
- Toggle developer mode for detailed info

### 3. **Analyze Damage**
- Click "Analyze Damage" button
- Wait for processing (2-5 seconds)
- View detection results with annotations

### 4. **Review Decision**
- See agent's decision (AUTO_APPROVE/REVIEW/ESCALATE)
- Expand decision trace for reasoning
- Review action items checklist

### 5. **Override (Optional)**
- Expand "Human Override" section
- Select new decision if needed
- Provide override reason (required)
- Submit for audit logging

### 6. **Explore Insights**
- View damage story and analysis
- Compare repair strategies
- See before/after preview
- Download assessment report

## ⚙️ Configuration

### Policy Configuration

Edit `policies/assessment_policy.yaml` to customize decision criteria:

```yaml
auto_approve:
  max_total_cost: 800
  max_damages: 2
  allowed_severities: [Light]
  excluded_types: [Broken Part]

escalate:
  min_total_cost: 2000
  min_severe_damages: 1
  critical_types: [Broken Part]
  max_area_percentage: 15
```

### Environment Variables

Key configuration options in `.env`:

- `CONFIDENCE_THRESHOLD` - Minimum detection confidence (0.0-1.0)
- `MODEL_PATH` - Path to custom trained model
- `ENABLE_AUDIT_LOGGING` - Enable/disable audit logs
- `LLM_BASE_URL` - Optional LLM endpoint (guidance only)

## 🧪 Testing

### Manual Testing

1. Place test images in `data/sample_images/`
2. Run the application
3. Upload and analyze test images
4. Verify detection accuracy and decisions

### Automated Testing

```bash
# Install dev dependencies
pip install pytest pytest-cov

# Run tests
pytest tests/ -v

# With coverage
pytest tests/ --cov=. --cov-report=html
```

## 📊 Model Information

### Current Model
- **Architecture:** YOLOv8n (base model for demo)
- **Classes:** 4 damage types
- **Input Size:** 640x640 pixels
- **Inference Time:** ~50-200ms (CPU)

### Training Custom Model

For production use, train a custom model:

1. Collect and annotate car damage dataset
2. Train YOLOv8 model:
```bash
yolo train data=car_damage.yaml model=yolov8n.pt epochs=100
```
3. Place trained model in `models/` directory
4. Update `MODEL_PATH` in `.env`

## 🔒 Security & Compliance

### Data Privacy
- No data sent to external services (unless LLM enabled)
- All processing done locally
- Images not stored permanently (configurable)

### Audit Trail
- All decisions logged with timestamps
- Override events recorded with reasons
- Policy references tracked
- Full compliance documentation

### Safety Features
- No black-box AI in critical decisions
- LLM completely optional and disableable
- Human override always available
- Deterministic, reproducible outcomes

## 🤝 Contributing

Contributions are welcome! Please follow these guidelines:

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🙏 Acknowledgments

- **YOLOv8** by Ultralytics for object detection
- **Streamlit** for the web framework
- **OpenCV** for image processing
- **Plotly** for visualizations

## 📞 Support

For questions, issues, or feature requests:

- Open an issue on GitHub
- Contact: [your-email@example.com]
- Documentation: [link-to-docs]

## 🗺️ Roadmap

### Planned Features

- [ ] API-first architecture with REST endpoints
- [ ] Multi-image/video ingestion
- [ ] Policy versioning and analytics
- [ ] Audit log persistence (database)
- [ ] PDF report generation
- [ ] Claims system integration
- [ ] Mobile app support
- [ ] Real-time collaboration features

### Future Enhancements

- Advanced damage classification (rust, corrosion, etc.)
- 3D damage visualization
- Repair cost prediction with ML
- Integration with parts databases
- Automated repair scheduling
- Customer portal

## 📈 Performance

### Benchmarks (CPU - Intel i7)
- Image upload: < 1s
- Damage detection: 2-5s
- Decision making: < 100ms
- Report generation: < 500ms

### Optimization Tips
- Use GPU for faster inference
- Reduce image size for quicker processing
- Enable caching for repeated analyses
- Batch process multiple images

## 🎓 Learn More

### Resources
- [YOLOv8 Documentation](https://docs.ultralytics.com/)
- [Streamlit Documentation](https://docs.streamlit.io/)
- [OpenCV Tutorials](https://docs.opencv.org/4.x/d9/df8/tutorial_root.html)
- [Computer Vision Best Practices](https://github.com/microsoft/computervision-recipes)

### Related Projects
- [Ultralytics YOLOv8](https://github.com/ultralytics/ultralytics)
- [Streamlit Gallery](https://streamlit.io/gallery)
- [OpenCV Examples](https://github.com/opencv/opencv)

---

**Built with ❤️ for high-trust AI systems**

*Last Updated: January 27, 2026*
