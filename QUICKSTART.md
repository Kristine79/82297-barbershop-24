# 🚀 Quick Start Guide - Car Damage Assessment AI

Get up and running in 5 minutes!

## Prerequisites

- Python 3.8+ installed
- pip package manager
- Modern web browser

## Installation (3 Steps)

### Step 1: Install Dependencies

```bash
# Navigate to project directory
cd /path/to/car-damage-assessment-ai

# Install required packages
python3 -m pip install -r requirements.txt
```

**Dependencies installed:**
- streamlit (web framework)
- opencv-python-headless (computer vision)
- numpy, pandas (data processing)
- plotly (visualizations)
- pyyaml, python-dotenv (configuration)

### Step 2: Verify Installation

```bash
# Quick syntax check
python3 -c "import streamlit; import cv2; print('✓ Installation successful!')"
```

### Step 3: Run the Application

```bash
# Start the application
streamlit run app.py
```

The application will automatically open in your browser at:
```
http://localhost:8501
```

## First Use (5 Steps)

### 1. Upload Image
- Click "Browse files" button
- Select a car image (JPG, JPEG, or PNG)
- Image should show vehicle damage

### 2. Configure Settings (Optional)
In the sidebar, adjust:
- **Confidence Threshold:** Detection sensitivity (default: 0.5)
- **Damage Types:** Select types to detect
- **Image Enhancement:** Enable for better quality
- **Developer Mode:** Show debug information

### 3. Analyze Damage
- Click the **"🔍 Analyze Damage"** button
- Wait for detection to complete (~1 second)
- View annotated image with bounding boxes

### 4. Review Results
Explore the comprehensive assessment:
- **Metrics Dashboard:** Total damages, cost, severity
- **AI Decision:** AUTO_APPROVE / HUMAN_REVIEW / ESCALATE
- **Decision Trace:** Complete reasoning chain
- **Customer Explanation:** User-friendly summary
- **Expert Insight:** Technical assessment
- **Damage Story:** Consequence prediction
- **Repair Strategies:** Multiple options with costs
- **Before/After Preview:** Simulated repair
- **Analytics Charts:** Distribution and severity

### 5. Take Action
- Follow recommended actions
- Override decision if needed (governance)
- Download assessment report (JSON)

## Example Workflow

```bash
# 1. Start application
streamlit run app.py

# 2. In browser:
#    - Upload car image
#    - Click "Analyze Damage"
#    - Review AI decision
#    - Explore insights
#    - Download report

# 3. Stop application
#    Press Ctrl+C in terminal
```

## Common Commands

### Run on Different Port
```bash
streamlit run app.py --server.port 8502
```

### Run with Remote Access
```bash
streamlit run app.py --server.address 0.0.0.0
```

### Check Python Version
```bash
python3 --version
```

### Update Dependencies
```bash
python3 -m pip install --upgrade -r requirements.txt
```

## Troubleshooting

### Issue: "No module named 'streamlit'"
**Solution:**
```bash
python3 -m pip install streamlit
```

### Issue: "No module named 'cv2'"
**Solution:**
```bash
python3 -m pip install opencv-python-headless
```

### Issue: Port 8501 already in use
**Solution:**
```bash
# Use different port
streamlit run app.py --server.port 8502
```

### Issue: Image upload fails
**Solution:**
- Check image format (JPG, JPEG, PNG only)
- Reduce image size (< 10MB)
- Ensure image is not corrupted

## Features Overview

### 🔍 Detection
- 4 damage types: Scratch, Dent, Broken Part, Paint Damage
- 3 severity levels: Light, Moderate, Severe
- Confidence scoring and cost estimation

### 🤖 AI Decision
- AUTO_APPROVE: Low-risk cases
- HUMAN_REVIEW: Moderate complexity
- ESCALATE: High-risk cases

### 📊 Analytics
- Damage distribution charts
- Severity analysis
- Comprehensive metrics
- Detailed detection table

### 🔧 Repair Strategies
- Standard, Premium, Economy options
- Cost and time estimates
- Detailed repair steps

### 🎨 Visualization
- Before/after repair preview
- Annotated detection images
- Interactive charts

### 👤 Governance
- Human override capability
- Complete audit trail
- Decision logging

## Configuration

### Optional: Environment Variables

```bash
# Copy example file
cp .env.example .env

# Edit .env (optional)
nano .env
```

### Optional: Customize Policies

```bash
# Edit decision policies
nano policies/damage_assessment_policy.yaml
```

## Next Steps

After successful setup:

1. **Read Documentation**
   - [README.md](README.md) - Full feature overview
   - [ARCHITECTURE.md](ARCHITECTURE.md) - System design
   - [INSTALLATION.md](INSTALLATION.md) - Detailed setup

2. **Test Features**
   - Upload different damage types
   - Try various severity levels
   - Test override functionality
   - Generate reports

3. **Customize**
   - Adjust detection thresholds
   - Modify decision policies
   - Add knowledge base content
   - Customize UI theme

4. **Integrate**
   - Connect to ticketing system
   - Add notification service
   - Implement authentication
   - Set up database

## Getting Help

### Resources
- **README.md** - Complete documentation
- **INSTALLATION.md** - Detailed setup guide
- **ARCHITECTURE.md** - System design
- **PROJECT_SUMMARY.md** - Feature overview

### Support
- Check documentation files
- Review code comments
- Test with sample images
- Verify dependencies installed

## System Requirements

### Minimum
- Python 3.8+
- 2GB RAM
- 500MB storage
- Modern browser

### Recommended
- Python 3.9+
- 4GB+ RAM
- 1GB storage
- Chrome/Firefox/Safari

## Demo Mode

The application runs in **demo mode** with simulated detections:
- Detection results are randomized
- Confidence scores are simulated
- Cost estimates are approximate
- For production, train a custom YOLO model

## Production Deployment

For production use:

1. Train custom YOLO model on real data
2. Set up production infrastructure
3. Implement authentication
4. Add database persistence
5. Configure monitoring
6. Perform security audit

## Quick Reference

### Start Application
```bash
streamlit run app.py
```

### Stop Application
```
Press Ctrl+C in terminal
```

### Access Application
```
http://localhost:8501
```

### Install Dependencies
```bash
python3 -m pip install -r requirements.txt
```

### Check Installation
```bash
python3 -c "import streamlit; print('OK')"
```

---

## 🎉 You're Ready!

The application is now running and ready to use. Upload a car image and start analyzing damage!

**Need help?** Check the documentation files or review the troubleshooting section above.

---

**Built with ❤️ for explainable AI in automotive damage assessment**
