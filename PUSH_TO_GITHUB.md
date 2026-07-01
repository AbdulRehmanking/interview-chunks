# 🚀 Push to GitHub — Step by Step

## First Time Setup

```bash
# 1. Go to github.com → New Repository
#    Name: interview-chunks
#    Public or Private
#    Do NOT initialize with README

# 2. Open terminal in your interview_chunks folder
cd interview_chunks

# 3. Initialize git
git init

# 4. Add your GitHub remote (replace YOUR_USERNAME)
git remote add origin https://github.com/YOUR_USERNAME/interview-chunks.git

# 5. Stage all files
git add .

# 6. First commit
git commit -m "feat: add all 11 interview code chunks"

# 7. Push to GitHub
git branch -M main
git push -u origin main
```

## Update After Changes

```bash
git add .
git commit -m "update: improve chunk 01 jwt auth"
git push
```

## Quick Reference Per Chunk

| Chunk | Run Command |
|-------|------------|
| 01 JWT Auth | `cd 01_jwt_auth && pip install -r requirements.txt && python app.py` |
| 02 LLM API | `cd 02_llm_api && python llm_client.py` |
| 03 RAG | `cd 03_rag_pipeline && python rag_pipeline.py` |
| 04 GenAI | `cd 04_generative_ai && python generative_ai.py` |
| 05 Automation | `cd 05_automation_workflows && python automation.py` |
| 06 Evaluation | `cd 06_evaluation_metrics && python evaluation.py` |
| 07 LangChain | `cd 07_langchain_llamaindex && python langchain_demo.py` |
| 08 REST API | `cd 08_restful_api && python rest_api.py` |
| 09 NLP | `cd 09_nlp_transformers && python nlp_transformers.py` |
| 10 Docker | `cd 10_docker_deployment && docker-compose up -d` |
| 11 Node.js | `cd 11_nodejs_backend && npm install && npm run dev` |

## Environment Variables Needed

Create a `.env` in each folder (copy from `.env.example`):

```env
JWT_SECRET_KEY=your_super_secret_key
API_KEY=your_api_key
ANTHROPIC_API_KEY=your_anthropic_key
OPENAI_API_KEY=your_openai_key
JWT_SECRET=your_node_jwt_secret
```
