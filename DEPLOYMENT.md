# Deployment Guide

This guide covers different deployment options for the Fire Department AI Analysis Service.

## 🚀 Deployment Options

### Option 1: Vercel (Serverless) - ✅ RECOMMENDED FOR YOUR USE CASE

**Best for**: Quick deployment, serverless architecture, cost-effective

#### Setup Steps:

1. **Use the serverless version**:
   ```bash
   # Rename the serverless version
   mv serverless_main.py main.py
   mv requirements-serverless.txt requirements.txt
   ```

2. **Set up API keys**:
   - Get an OpenAI API key from [OpenAI](https://platform.openai.com/api-keys)
   - Or get an Anthropic API key from [Anthropic](https://console.anthropic.com/)

3. **Deploy to Vercel**:
   ```bash
   # Install Vercel CLI
   npm i -g vercel
   
   # Deploy
   vercel
   ```

4. **Set environment variables in Vercel dashboard**:
   ```
   OPENAI_API_KEY=your_openai_key_here
   AI_PROVIDER=openai
   ```

#### Pros:
- ✅ Works with your GitHub → Vercel workflow
- ✅ Serverless (pay per use)
- ✅ Automatic scaling
- ✅ Easy to deploy

#### Cons:
- ❌ Requires external AI API (costs money)
- ❌ No local Ollama support

---

### Option 2: Railway - ✅ GOOD FOR OLLAMA

**Best for**: Docker deployment with Ollama support

#### Setup Steps:

1. **Push to GitHub** (as you planned)

2. **Connect to Railway**:
   - Go to [Railway](https://railway.app)
   - Connect your GitHub repo
   - Railway will auto-detect the `railway.json` config

3. **Set up Ollama**:
   - Railway will run your Docker container
   - You'll need to set up Ollama separately or use a hosted Ollama service

#### Pros:
- ✅ Supports Docker
- ✅ Can run Ollama
- ✅ Easy GitHub integration

#### Cons:
- ❌ More expensive than Vercel
- ❌ Requires separate Ollama setup

---

### Option 3: Render - ✅ GOOD ALTERNATIVE

**Best for**: Simple deployment with good free tier

#### Setup Steps:

1. **Push to GitHub**

2. **Connect to Render**:
   - Go to [Render](https://render.com)
   - Connect your GitHub repo
   - Use the `render.yaml` config

3. **Set environment variables**:
   ```
   OLLAMA_BASE_URL=https://your-ollama-instance.com:11434
   OLLAMA_MODEL=llama2
   ```

#### Pros:
- ✅ Good free tier
- ✅ Easy setup
- ✅ Supports Docker

#### Cons:
- ❌ Need external Ollama instance

---

### Option 4: Self-Hosted VPS - ✅ BEST FOR OLLAMA

**Best for**: Full control, running Ollama locally

#### Setup Steps:

1. **Get a VPS** (DigitalOcean, Linode, AWS EC2, etc.)

2. **Install Docker**:
   ```bash
   curl -fsSL https://get.docker.com -o get-docker.sh
   sh get-docker.sh
   ```

3. **Clone and deploy**:
   ```bash
   git clone your-repo
   cd your-repo
   docker-compose up -d
   ```

4. **Set up Ollama**:
   ```bash
   # Install Ollama
   curl -fsSL https://ollama.ai/install.sh | sh
   
   # Pull a model
   ollama pull llama2
   ```

#### Pros:
- ✅ Full control
- ✅ Can run Ollama locally
- ✅ Most cost-effective for heavy usage

#### Cons:
- ❌ Requires server management
- ❌ More setup work

---

## 🎯 RECOMMENDATION FOR YOU

Since you want to use **GitHub → Vercel**, I recommend:

### **Use the Serverless Version (Option 1)**

1. **Switch to serverless version**:
   ```bash
   # In your project directory
   mv main.py main_ollama.py  # Backup original
   mv serverless_main.py main.py  # Use serverless version
   mv requirements.txt requirements_ollama.txt  # Backup original
   mv requirements-serverless.txt requirements.txt  # Use serverless requirements
   ```

2. **Get an OpenAI API key** (cheapest option)

3. **Deploy to Vercel**:
   ```bash
   vercel
   ```

4. **Set environment variables**:
   - `OPENAI_API_KEY=your_key_here`
   - `AI_PROVIDER=openai`

### **Why This Works Best for You:**

- ✅ **Uses your planned workflow**: GitHub → Vercel
- ✅ **Serverless**: Pay only for what you use
- ✅ **Same API**: Identical endpoints as the Ollama version
- ✅ **Easy to maintain**: No server management
- ✅ **Scales automatically**: Handles traffic spikes

### **Cost Comparison:**

- **Vercel + OpenAI**: ~$0.002 per request (very cheap)
- **Railway + Ollama**: ~$5-20/month (fixed cost)
- **Self-hosted**: ~$5-50/month (depends on server)

## 🔧 Quick Start Commands

```bash
# For Vercel deployment (recommended)
git add .
git commit -m "Add serverless version for Vercel"
git push origin main

# Then deploy to Vercel
vercel

# Set environment variables in Vercel dashboard
# OPENAI_API_KEY=your_key_here
# AI_PROVIDER=openai
```

Your API will be available at `https://your-project.vercel.app` and work exactly like the Ollama version!

