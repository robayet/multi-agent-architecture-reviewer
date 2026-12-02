# LLM Provider Usage Guide
**Multi-Agent Architecture Review System**

This guide explains how to use different LLM providers (Local Ollama, OpenRouter, Google Gemini) and switch between them for architecture reviews.

## 🏠 Local Ollama Setup & Usage

### Step 1: Install Ollama
```bash
# macOS
brew install ollama

# Linux
curl -fsSL https://ollama.ai/install.sh | sh

# Windows
# Download from https://ollama.ai/download
```

### Step 2: Start Ollama Service
```bash
# Start Ollama daemon
ollama serve
```

### Step 3: Download Models
```bash
# Download recommended models for architecture review
ollama pull llama3.1:8b      # Fast, good for most reviews
ollama pull llama3.1:70b     # Slower but more detailed analysis
ollama pull qwen2.5:14b      # Good balance of speed and quality
ollama pull mistral-nemo     # Efficient for technical analysis
ollama pull codellama:13b    # Specialized for code/architecture analysis

# List available models
ollama list
```

### Step 4: Configure Environment
```bash
# Set Ollama as default provider
export DEFAULT_LLM_PROVIDER=ollama
export OLLAMA_MODEL=llama3.1:8b
export OLLAMA_BASE_URL=http://localhost:11434
```

### Step 5: Use Ollama for Reviews
```bash
# Review with Ollama (default model)
python src/main.py review document.pdf --provider ollama

# Review with specific Ollama model
OLLAMA_MODEL=llama3.1:70b python src/main.py review document.pdf --provider ollama

# Batch review with Ollama
python src/main.py batch --provider ollama
```

## 🌐 OpenRouter Usage

### Step 1: Get API Key
1. Sign up at [OpenRouter.ai](https://openrouter.ai)
2. Get your API key from the dashboard
3. Add credits to your account

### Step 2: Configure Environment
```bash
# Set OpenRouter API key
export OPENROUTER_API_KEY=your_openrouter_api_key_here

# Or add to .env file
echo "OPENROUTER_API_KEY=your_key_here" >> .env
```

### Step 3: Use OpenRouter
```bash
# Review with OpenRouter (default: Qwen2.5-VL-72B)
python src/main.py review document.pdf --provider openrouter

# Use specific OpenRouter model
python src/main.py review document.pdf --provider openrouter

# Batch review with OpenRouter
python src/main.py batch --provider openrouter
```

## 🔍 Google Gemini Usage

### Step 1: Get API Key
1. Go to [Google AI Studio](https://makersuite.google.com/app/apikey)
2. Create a new API key
3. Enable the Gemini API

### Step 2: Configure Environment
```bash
# Set Gemini API key
export GOOGLE_API_KEY=your_google_api_key_here

# Or add to .env file
echo "GOOGLE_API_KEY=your_key_here" >> .env
```

### Step 3: Use Gemini
```bash
# Review with Gemini
python src/main.py review document.pdf --provider gemini

# Batch review with Gemini
python src/main.py batch --provider gemini
```

## 🔄 Switching Between Providers

### Method 1: Command Line Arguments
```bash
# Switch provider per command
python src/main.py review doc1.pdf --provider ollama
python src/main.py review doc2.pdf --provider openrouter
python src/main.py review doc3.pdf --provider gemini
```

### Method 2: Environment Variables
```bash
# Set default provider
export DEFAULT_LLM_PROVIDER=ollama
python src/main.py review document.pdf

# Temporarily switch
DEFAULT_LLM_PROVIDER=gemini python src/main.py review document.pdf
```

### Method 3: Interactive Provider Selection
```bash
# Test all providers and choose
python src/main.py test
python src/main.py status
```

### Method 4: Batch Processing with Different Providers
```bash
# Review different documents with different providers
python src/main.py review critical_doc.pdf --provider gemini      # Most accurate
python src/main.py review standard_doc.pdf --provider ollama      # Local & fast
python src/main.py review large_batch/ --provider openrouter      # Cost-effective
```

## 📊 Provider Comparison

| Provider | Cost | Speed | Quality | Privacy | Vision Support |
|----------|------|-------|---------|---------|----------------|
| **Ollama** | Free | Fast | Good | 100% Local | Limited |
| **OpenRouter** | Low | Medium | Excellent | API-based | Yes (Multi-model) |
| **Gemini** | Medium | Fast | Excellent | API-based | Yes (Native) |

## 🎯 Recommended Usage Patterns

### For Privacy-Sensitive Documents
```bash
# Use local Ollama for confidential reviews
export DEFAULT_LLM_PROVIDER=ollama
export OLLAMA_MODEL=llama3.1:70b
python src/main.py review confidential_architecture.pdf --provider ollama
```

### For High-Quality Analysis
```bash
# Use Gemini for critical architecture decisions
python src/main.py review critical_system_design.pdf --provider gemini
```

### For Cost-Effective Batch Processing
```bash
# Use OpenRouter for large volumes
python src/main.py batch --input ./documents/ --provider openrouter
```

### For Mixed Workloads
```bash
# Initial analysis with Ollama (fast, local)
python src/main.py review draft_architecture.pdf --provider ollama

# Final review with Gemini (high quality)
python src/main.py review final_architecture.pdf --provider gemini
```

## 🔧 Advanced Configuration

### Ollama Model Selection
```bash
# Performance vs Quality trade-offs
export OLLAMA_MODEL=llama3.1:8b      # Fast, 8GB RAM
export OLLAMA_MODEL=llama3.1:70b     # Slow, 64GB+ RAM  
export OLLAMA_MODEL=qwen2.5:14b      # Balanced, 16GB RAM
```

### OpenRouter Model Selection
The system automatically uses the best available model, but you can configure specific models in the LLM provider configuration.

### Custom Provider Settings
```bash
# Ollama custom endpoint
export OLLAMA_BASE_URL=http://your-ollama-server:11434

# Custom timeouts and parameters
export LLM_TIMEOUT=300
export LLM_MAX_TOKENS=8000
```

## 🚀 Quick Start Examples

### Example 1: Local Development with Ollama
```bash
# Setup
ollama serve &
ollama pull llama3.1:8b
export DEFAULT_LLM_PROVIDER=ollama

# Review
python src/main.py review architecture.pdf
```

### Example 2: Production Review with Multiple Providers
```bash
# Initial fast review with Ollama
python src/main.py review doc.pdf --provider ollama -o initial_review.json

# Detailed review with Gemini
python src/main.py review doc.pdf --provider gemini -o detailed_review.json

# Cost-effective batch with OpenRouter
python src/main.py batch --provider openrouter
```

### Example 3: Provider Testing
```bash
# Test all providers
python src/main.py test --provider ollama
python src/main.py test --provider openrouter  
python src/main.py test --provider gemini

# Check system status
python src/main.py status
```

## 🔍 Troubleshooting

### Ollama Issues
```bash
# Check if Ollama is running
curl http://localhost:11434/api/tags

# Restart Ollama
pkill ollama
ollama serve

# Check model download
ollama list
```

### API Key Issues
```bash
# Verify environment variables
echo $OPENROUTER_API_KEY
echo $GOOGLE_API_KEY

# Test API connectivity
python src/main.py test --provider openrouter
python src/main.py test --provider gemini
```

### Performance Issues
```bash
# Monitor Ollama resource usage
ollama ps

# Check system resources
top -p $(pgrep ollama)

# Use smaller models for limited resources
export OLLAMA_MODEL=llama3.1:8b
```

## 💡 Best Practices

1. **Use Ollama for development and testing** (free, private)
2. **Use Gemini for critical production reviews** (highest quality)
3. **Use OpenRouter for cost-effective scaling** (good balance)
4. **Test providers before important reviews** (ensure availability)
5. **Keep multiple providers configured** (redundancy)
6. **Monitor costs with cloud providers** (set budgets)
7. **Use local models for sensitive data** (privacy compliance)

## 📋 Environment Template

Create a `.env` file with all provider configurations:

```bash
# Default provider
DEFAULT_LLM_PROVIDER=ollama

# Ollama configuration
OLLAMA_MODEL=llama3.1:8b
OLLAMA_BASE_URL=http://localhost:11434

# OpenRouter configuration  
OPENROUTER_API_KEY=your_openrouter_key_here

# Google Gemini configuration
GOOGLE_API_KEY=your_google_api_key_here

# System paths
GUIDELINES_PATH=./data/guidelines/
GARTNER_REFERENCE_PATH=./data/gartner_reference/
TECH_COMPONENTS_PATH=./data/tech_components/
```

This setup gives you maximum flexibility to use local Ollama for privacy and development, while having cloud options available for high-quality production reviews and cost-effective scaling.