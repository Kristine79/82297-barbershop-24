# System Architecture - Car Damage Assessment AI

## Overview

The Car Damage Assessment AI is a high-trust, explainable AI system designed for automated vehicle damage assessment. It combines computer vision, rule-based decision-making, and human governance to provide transparent, auditable damage assessments.

## Architecture Principles

### 1. **Explainability First**
- Every decision has a complete reasoning trace
- No black-box AI in critical decision paths
- Policy-driven, deterministic outcomes

### 2. **Human Authority**
- AI assists, humans decide
- Override capability on all decisions
- Governance-first design

### 3. **Auditability**
- Complete decision logging
- Override event tracking
- Policy version control

### 4. **Safety & Compliance**
- Regulated environment ready
- Full audit trail
- Explicit, versioned policies

## System Components

### 1. Computer Vision Layer

**File:** `car_damage_detector.py`

**Responsibilities:**
- Image preprocessing and enhancement
- Damage detection using YOLO-compatible interface
- Bounding box generation
- Confidence scoring
- Area percentage calculation

**Key Classes:**
- `CarDamageDetector` - Main detection engine

**Detection Pipeline:**
```
Input Image → Preprocessing → Detection → Classification → Output
```

**Damage Types:**
- Scratches
- Dents
- Broken Parts
- Paint Damage

**Severity Levels:**
- Light (< threshold)
- Moderate (threshold to 2x threshold)
- Severe (> 2x threshold)

### 2. Agentic Decision System

**Directory:** `agentic/`

#### 2.1 Decision Agent (`decision_agent.py`)

**Responsibilities:**
- Policy evaluation
- Rule-based decision logic
- Knowledge base retrieval
- Reasoning generation

**Decision Flow:**
```
Damage Signal → Policy Evaluation → Decision Output
                      ↓
              Knowledge Retrieval
```

**Decision Types:**
- `AUTO_APPROVE` - Low risk, high confidence
- `HUMAN_REVIEW` - Moderate complexity
- `ESCALATE` - High risk, complex cases

**Decision Rules:**
1. Confidence < 0.7 → HUMAN_REVIEW
2. Severity = Severe OR Cost > $1500 → ESCALATE
3. Damage Type = Broken Part → ESCALATE
4. Severity = Light AND Confidence ≥ 0.85 AND Cost < $500 → AUTO_APPROVE
5. Default → HUMAN_REVIEW

#### 2.2 Adapters (`adapters.py`)

**Responsibilities:**
- Convert detections to normalized signals
- Select primary detection
- Aggregate multiple detections

**Functions:**
- `pick_primary_detection()` - Select most severe damage
- `detection_to_damage_signal()` - Normalize detection data
- `aggregate_detections()` - Summarize multiple damages

#### 2.3 Explainer (`explainer.py`)

**Responsibilities:**
- Generate customer-friendly explanations
- Build expert technical insights
- Format knowledge base results

**Functions:**
- `build_customer_explanation()` - User-facing explanation
- `build_expert_insight()` - Technical assessment
- `format_kb_insights()` - Knowledge base formatting

#### 2.4 Strategies (`strategies.py`)

**Responsibilities:**
- Generate repair strategy options
- Predict damage progression
- Calculate cost/time estimates

**Functions:**
- `build_repair_strategies()` - Multiple repair options
- `build_damage_story()` - Consequence prediction

**Strategy Types:**
- Standard Repair (recommended)
- Premium Repair (OEM parts, extended warranty)
- Economy Repair (cost-effective, light damage only)

#### 2.5 Trace (`trace.py`)

**Responsibilities:**
- Build decision trace
- Document reasoning chain
- Assess risk and complexity

**Functions:**
- `build_decision_trace()` - Complete reasoning chain
- `format_trace_for_display()` - Human-readable format

**Trace Steps:**
1. Damage Detection
2. Signal Analysis
3. Policy Evaluation
4. Decision Output
5. Knowledge Base Insights

#### 2.6 Vision (`vision/after_inpaint.py`)

**Responsibilities:**
- Generate before/after previews
- Simulate repair outcomes
- Create comparison views

**Functions:**
- `make_repaired_after_preview()` - AI-powered repair simulation
- `create_comparison_view()` - Side-by-side comparison
- `create_mask_overlay()` - Damage area visualization

### 3. Policy Engine

**File:** `policies/damage_assessment_policy.yaml`

**Structure:**
```yaml
auto_approve:
  max_cost: 500
  min_confidence: 0.85
  allowed_severities: [Light]

human_review:
  triggers:
    - confidence_below: 0.7
    - severity_level: Moderate

escalate:
  triggers:
    - severity_level: Severe
    - cost_above: 1500
```

**Features:**
- YAML-based configuration
- Version controlled
- Explicit thresholds
- Auditable changes

### 4. Knowledge Base

**File:** `knowledge/repair_procedures.md`

**Contents:**
- Standard Operating Procedures (SOPs)
- Repair guidelines
- Quality standards
- Safety protocols

**SOPs:**
- SOP-101: Scratch Repair
- SOP-102: Dent Assessment
- SOP-103: Part Replacement
- SOP-104: Paint Damage
- SOP-105: Quality Assurance

### 5. User Interface

**File:** `app.py`

**Framework:** Streamlit

**Components:**
- Hero section with features
- Image upload interface
- Detection visualization
- Decision display
- Action buttons
- Analytics dashboard
- Report generation

**Workflow:**
```
Upload → Analyze → Decision → Actions → Report
```

### 6. Utilities

**File:** `utils.py`

**Functions:**
- `enhance_image()` - Image quality improvement
- `calculate_damage_stats()` - Statistics computation
- `create_damage_mask()` - Mask generation
- `format_currency()` - Currency formatting
- `get_severity_emoji()` - Visual indicators

## Data Flow

### End-to-End Flow

```
1. User uploads image
   ↓
2. Image preprocessing (optional enhancement)
   ↓
3. Damage detection (CarDamageDetector)
   ↓
4. Detection results with bounding boxes
   ↓
5. Primary detection selection (adapters)
   ↓
6. Signal normalization (adapters)
   ↓
7. Decision evaluation (DecisionAgent)
   ↓
8. Policy application + KB retrieval
   ↓
9. Decision output with reasoning
   ↓
10. Explanation generation (explainer)
   ↓
11. Strategy generation (strategies)
   ↓
12. Visualization (charts, before/after)
   ↓
13. Action buttons (context-aware)
   ↓
14. Report generation (optional)
```

## Decision Logic

### Decision Matrix

| Condition | Decision |
|-----------|----------|
| Confidence < 0.7 | HUMAN_REVIEW |
| Severity = Severe | ESCALATE |
| Cost > $1500 | ESCALATE |
| Type = Broken Part | ESCALATE |
| Severity = Light + Confidence ≥ 0.85 + Cost < $500 | AUTO_APPROVE |
| Severity = Moderate | HUMAN_REVIEW |
| Default | HUMAN_REVIEW |

### Risk Assessment

**Risk Levels:**
- **High:** Severe damage OR cost > $1500
- **Medium:** Moderate damage OR cost $500-$1500
- **Low:** Light damage AND cost < $500

**Complexity Levels:**
- **High:** Broken parts OR severe damage
- **Medium:** Moderate damage
- **Low:** Light damage

**Urgency Levels:**
- **Critical:** Broken part + severe
- **High:** Severe damage
- **Medium:** Moderate damage
- **Low:** Light damage

## Integration Points

### External Systems

1. **Ticketing System**
   - Create repair tickets
   - Track work orders
   - Status updates

2. **Notification Service**
   - Email notifications
   - SMS alerts
   - Push notifications

3. **Workflow Management**
   - Review queues
   - Assignment routing
   - SLA tracking

4. **Document Management**
   - Photo storage
   - Report archival
   - Audit logs

5. **Pricing API**
   - Real-time cost estimates
   - Parts pricing
   - Labor rates

## Security Architecture

### Authentication & Authorization
- User authentication (to be implemented)
- Role-based access control
- Operator permissions
- Senior assessor privileges

### Data Security
- Encrypted data transmission
- Secure file storage
- API key management
- Environment variable protection

### Audit Trail
- All decisions logged
- Override events tracked
- Policy changes versioned
- User actions recorded

## Scalability Considerations

### Current Architecture
- Single-instance Streamlit app
- In-memory session state
- Synchronous processing

### Future Enhancements
- API-first architecture
- Microservices design
- Async processing
- Database persistence
- Load balancing
- Caching layer

## Performance Optimization

### Current Optimizations
- OpenCV headless (no GUI overhead)
- Efficient numpy operations
- Lazy loading of models
- Session state caching

### Future Optimizations
- GPU acceleration for CV
- Model quantization
- Image compression
- CDN for static assets
- Database indexing

## Monitoring & Observability

### Metrics to Track
- Detection accuracy
- Decision distribution
- Processing time
- Override rate
- User satisfaction

### Logging
- Application logs
- Error tracking
- Performance metrics
- Audit events

## Deployment Architecture

### Development
```
Local Machine → Streamlit Dev Server → Browser
```

### Production (Recommended)
```
Load Balancer → App Servers → Database
                    ↓
              File Storage
                    ↓
              Monitoring
```

## Technology Stack

### Core Technologies
- **Python 3.8+** - Programming language
- **Streamlit** - Web framework
- **OpenCV** - Computer vision
- **NumPy** - Numerical computing
- **Pandas** - Data manipulation
- **Plotly** - Visualizations

### Supporting Technologies
- **YAML** - Policy configuration
- **Markdown** - Knowledge base
- **JSON** - Data interchange
- **dotenv** - Environment management

## Design Patterns

### Patterns Used

1. **Adapter Pattern**
   - Convert detections to signals
   - Normalize data formats

2. **Strategy Pattern**
   - Multiple repair strategies
   - Pluggable decision logic

3. **Factory Pattern**
   - Detection creation
   - Strategy generation

4. **Observer Pattern**
   - Session state management
   - Event tracking

5. **Chain of Responsibility**
   - Decision trace building
   - Policy evaluation

## Testing Strategy

### Unit Tests
- Individual function testing
- Component isolation
- Mock external dependencies

### Integration Tests
- End-to-end workflows
- Component interaction
- Data flow validation

### UI Tests
- User interaction flows
- Visual regression
- Accessibility

## Future Architecture

### Planned Enhancements

1. **API Layer**
   - RESTful API
   - GraphQL support
   - Webhook integration

2. **Database Layer**
   - PostgreSQL for persistence
   - Redis for caching
   - S3 for file storage

3. **ML Pipeline**
   - Model training pipeline
   - A/B testing framework
   - Performance monitoring

4. **Microservices**
   - Detection service
   - Decision service
   - Notification service
   - Reporting service

---

This architecture provides a solid foundation for a production-ready, explainable AI system for vehicle damage assessment.
