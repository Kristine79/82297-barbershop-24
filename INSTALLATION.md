# Installation Guide - Car Damage Assessment AI

## Prerequisites

- Python 3.8 or higher
- pip (Python package manager)
- 2GB RAM minimum
- Modern web browser

## Installation Methods

### Method 1: Standard Installation (Recommended)

1. **Verify Python Installation**
```bash
python3 --version
# Should show Python 3.8 or higher
```

2. **Install pip (if not already installed)**

**On Ubuntu/Debian:**
```bash
sudo apt-get update
sudo apt-get install python3-pip
```

**On Amazon Linux 2023:**
```bash
sudo dnf install python3-pip
```

**On macOS:**
```bash
# pip is usually included with Python
# If not, install via:
curl https://bootstrap.pypa.io/get-pip.py -o get-pip.py
python3 get-pip.py
```

**On Windows:**
```bash
# Download and install Python from python.org
# pip is included by default
```

3. **Install Dependencies**
```bash
cd /path/to/car-damage-assessment-ai
python3 -m pip install -r requirements.txt
```

4. **Verify Installation**
```bash
python3 -c "import streamlit; import cv2; import numpy; print('✓ All dependencies installed successfully')"
```

### Method 2: Virtual Environment (Best Practice)

1. **Create Virtual Environment**
```bash
cd /path/to/car-damage-assessment-ai
python3 -m venv venv
```

2. **Activate Virtual Environment**

**On Linux/macOS:**
```bash
source venv/bin/activate
```

**On Windows:**
```bash
venv\Scripts\activate
```

3. **Install Dependencies**
```bash
pip install -r requirements.txt
```

4. **Verify Installation**
```bash
python -c "import streamlit; print('✓ Installation successful')"
```

### Method 3: Docker (Coming Soon)

Docker support will be added in future releases.

## Running the Application

### Start the Application

```bash
streamlit run app.py
```

The application will automatically open in your browser at:
```
http://localhost:8501
```

### Custom Port

If port 8501 is already in use:
```bash
streamlit run app.py --server.port 8502
```

### Custom Host (for remote access)

```bash
streamlit run app.py --server.address 0.0.0.0
```

## Configuration

### Environment Variables

1. **Copy example environment file:**
```bash
cp .env.example .env
```

2. **Edit .env file:**
```bash
# Optional LLM Configuration
LLM_BASE_URL=https://api.openai.com/v1
LLM_API_KEY=your_api_key_here
LLM_MODEL=gpt-3.5-turbo

# Detection Configuration
CONFIDENCE_THRESHOLD=0.5

# Application Settings
DEBUG_MODE=false
```

### Policy Configuration

Edit `policies/damage_assessment_policy.yaml` to customize decision rules:
- Auto-approval thresholds
- Human review triggers
- Escalation criteria
- Cost limits

## Troubleshooting

### Issue: "No module named 'streamlit'"

**Solution:**
```bash
pip install streamlit
```

### Issue: "No module named 'cv2'"

**Solution:**
```bash
pip install opencv-python-headless
```

### Issue: Port 8501 already in use

**Solution:**
```bash
# Find and kill the process
lsof -ti:8501 | xargs kill -9

# Or use a different port
streamlit run app.py --server.port 8502
```

### Issue: Import errors on Linux

**Solution:**
```bash
# Install system dependencies
sudo apt-get install python3-dev libgl1-mesa-glx libglib2.0-0
```

### Issue: Slow performance

**Solutions:**
- Reduce image size before upload
- Disable image enhancement in sidebar
- Close other browser tabs
- Increase system RAM

## System Requirements

### Minimum Requirements
- CPU: 2 cores
- RAM: 2GB
- Storage: 500MB
- OS: Linux, macOS, Windows

### Recommended Requirements
- CPU: 4+ cores
- RAM: 4GB+
- Storage: 1GB
- OS: Linux (Ubuntu 20.04+), macOS 11+, Windows 10+

## Dependencies

The application requires the following Python packages:

```
streamlit          # Web application framework
numpy              # Numerical computing
pandas             # Data manipulation
pillow             # Image processing
opencv-python-headless  # Computer vision
plotly             # Interactive visualizations
python-dotenv      # Environment variables
pyyaml             # YAML parsing
requests           # HTTP client
```

## Verification

### Test the Installation

1. **Check Python syntax:**
```bash
python3 -c "import ast; ast.parse(open('app.py').read()); print('✓ Syntax OK')"
```

2. **Check imports:**
```bash
python3 -c "from car_damage_detector import CarDamageDetector; print('✓ Imports OK')"
```

3. **Run application:**
```bash
streamlit run app.py
```

4. **Upload a test image and verify:**
   - Image uploads successfully
   - Damage detection runs
   - Decision system works
   - Charts display correctly
   - Report downloads

## Next Steps

After successful installation:

1. Read the [README.md](README.md) for feature overview
2. Review [knowledge/repair_procedures.md](knowledge/repair_procedures.md) for SOPs
3. Customize [policies/damage_assessment_policy.yaml](policies/damage_assessment_policy.yaml)
4. Upload test images to `data/sample_images/`
5. Start using the application!

## Getting Help

If you encounter issues:

1. Check this installation guide
2. Review error messages carefully
3. Verify all dependencies are installed
4. Check Python version compatibility
5. Ensure sufficient system resources

## Production Deployment

For production deployment:

1. Use a production WSGI server (not Streamlit's dev server)
2. Set up proper authentication
3. Configure HTTPS/SSL
4. Set up monitoring and logging
5. Use a production database for audit logs
6. Train a custom YOLO model on real data
7. Implement proper error handling
8. Set up backup and recovery

## Security Notes

- Never commit `.env` file with real API keys
- Use environment variables for sensitive data
- Implement proper authentication for production
- Regularly update dependencies
- Follow security best practices

---

**Installation Complete!** 🎉

You're now ready to use the Car Damage Assessment AI system.
