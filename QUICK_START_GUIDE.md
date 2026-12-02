# 🚀 Quick Start Guide
**Multi-Agent Architecture Review System - Optimized Edition**

## 📦 Installation (5 minutes)

```bash
# 1. Clone and setup
git clone <repository-url>
cd multi-agent-review
python3 -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt

# 2. Quick setup
./quickstart.sh
```

## 🎛️ Choose Your LLM Provider (2 minutes)

### Option A: Local Ollama (Free, Private) ⭐ Recommended for Development
```bash
# Install and setup Ollama
brew install ollama  # macOS (or download from ollama.ai)
ollama serve

# Download a model
ollama pull llama3.1:8b  # Fast model (8GB RAM)
# ollama pull llama3.1:70b  # High quality model (64GB+ RAM)

# Set as default
./switch_provider.py set ollama llama3.1:8b
```

### Option B: OpenRouter (Cloud, Cost-Effective) ⭐ Recommended for Production
```bash
# Get API key from https://openrouter.ai/
export OPENROUTER_API_KEY=your_key_here
echo "OPENROUTER_API_KEY=your_key_here" >> .env

# Set as default
./switch_provider.py set openrouter
```

### Option C: Google Gemini (Cloud, Highest Quality) ⭐ Recommended for Critical Reviews
```bash
# Get API key from https://makersuite.google.com/
export GOOGLE_API_KEY=your_key_here
echo "GOOGLE_API_KEY=your_key_here" >> .env

# Set as default
./switch_provider.py set gemini
```

### Interactive Setup
```bash
# Let the system guide you through setup
./switch_provider.py interactive
```

## 🧪 Test Your Setup (1 minute)

```bash
# Test your provider configuration
./switch_provider.py test

# Or test the full system
python src/main.py test
```

## 📄 Review Your First Document (2 minutes)

### Single Document Review
```bash
# Place a PDF, TXT, DOC, or DOCX file and review it
python src/main.py review input/sample_architecture.txt

# With specific provider
python src/main.py review your_document.pdf --provider ollama

# Save report
python src/main.py review document.pdf -o my_report.json
```

### Batch Review Multiple Documents
```bash
# Put documents in input/ folder and run batch review
python src/main.py batch

# Custom folders
python src/main.py batch --input ./my-docs --output ./my-reports
```

## 🎯 Quick Use Cases

### 🏠 Privacy-First Development
```bash
# Use local Ollama for sensitive documents
./switch_provider.py set ollama llama3.1:8b
python src/main.py review confidential_architecture.pdf
```

### ⚡ Fast Batch Processing
```bash
# Use OpenRouter for cost-effective scaling
./switch_provider.py set openrouter
python src/main.py batch --input ./documents/
```

### 🎖️ High-Quality Critical Reviews
```bash
# Use Gemini for important architecture decisions
./switch_provider.py set gemini
python src/main.py review critical_system_design.pdf
```

### 🔄 Mixed Workflow
```bash
# Draft review with local Ollama (fast, free)
python src/main.py review draft.pdf --provider ollama

# Final review with Gemini (high quality)
python src/main.py review final.pdf --provider gemini
```

## 📊 Understanding Results

Your review will generate:

1. **Comprehensive Analysis** - Multi-agent specialist review
2. **Vision Analysis** - Architecture diagrams analysis (for PDFs)
3. **Gartner Comparison** - Industry standards alignment
4. **Actionable Recommendations** - Prioritized improvement suggestions
5. **Compliance Assessment** - Regulatory and security validation

### Sample Output
```json
{
  "summary": {
    "overall_status": "Reviewed",
    "gartner_alignment": "Medium",
    "alignment_score": 68.5,
    "diagrams_analyzed": 5,
    "key_findings": [
      "Strong microservices architecture design",
      "Security controls need enhancement"
    ],
    "priority_recommendations": [
      "Implement API gateway",
      "Add distributed tracing"
    ]
  }
}
```

## 🛠️ Advanced Usage

### Switch Providers On-the-Fly
```bash
# Switch between providers as needed
./switch_provider.py set ollama    # For development
./switch_provider.py set gemini    # For critical reviews
./switch_provider.py set openrouter # For production scaling
```

### Check System Status
```bash
python src/main.py status
```

### Test Specific Providers
```bash
./switch_provider.py test ollama
./switch_provider.py test openrouter
./switch_provider.py test gemini
```

## 🎉 Key Benefits

### 💰 Cost Optimized
- **83% fewer LLM calls** than traditional multi-agent systems
- **Significant cost savings** for production use
- **Local option available** (Ollama) for zero API costs

### 🔍 Vision AI Integration
- **Automatically analyzes architecture diagrams** in PDFs
- **Understands visual architecture patterns**
- **Extracts insights from flowcharts and diagrams**

### 🎯 Quality Maintained
- **All specialist perspectives preserved** (Security, Performance, Integration, etc.)
- **Industry standards validation** with Gartner references
- **Comprehensive compliance checking**

### 🚀 Production Ready
- **Multiple LLM provider support** for redundancy
- **Batch processing** for enterprise scale
- **Detailed reporting** with actionable insights

## 📚 Need Help?

- **Full Documentation**: [`README.md`](README.md)
- **Provider Setup Guide**: [`LLM_PROVIDER_USAGE_GUIDE.md`](LLM_PROVIDER_USAGE_GUIDE.md)
- **System Status**: `python src/main.py status`
- **Test Configuration**: `python src/main.py test`

## 🏃‍♂️ Get Started Now!

```bash
# 1. Quick setup
./quickstart.sh

# 2. Choose provider (interactive)
./switch_provider.py

# 3. Test it
python src/main.py test

# 4. Review your first document
python src/main.py review input/sample_architecture.txt

# 🎉 You're ready!
```

---

**Questions?** Check the troubleshooting section in [`README.md`](README.md) or run `./switch_provider.py test` to diagnose issues.