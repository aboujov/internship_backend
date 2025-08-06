import os
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form
from app.auth.auth import get_current_user
from app import models
from pydantic import BaseModel
from typing import List
import requests
import textract
import re

router = APIRouter(prefix="/ai", tags=["ai"])

class PromptRequest(BaseModel):
    prompt: str

class CVRankingRequest(BaseModel):
    job: str
    cvs: List[str]

@router.post("/ask")
async def rank_uploaded_cvs(
    job: str = Form(...),
    files: List[UploadFile] = File(...),
    current_user: models.User = Depends(get_current_user)
):
    if "ranking" not in current_user.role.access_list:
        raise HTTPException(status_code=403, detail="Access denied")

    if not files or len(files) == 0:
     return {
        "message": "I cannot rank candidates because no CV files were provided. Please upload at least one CV file to proceed."
      }

    ALLOWED_EXTENSIONS = {".pdf", ".docx", ".doc"}
    
    extracted_cvs = []
    for file in files:
        ext = os.path.splitext(file.filename)[1].lower()
        if ext not in ALLOWED_EXTENSIONS:
          return {
            "message": f"Invalid file type: {file.filename}. Only PDF and Word documents are supported."
          }
        content = await file.read()
        if not content:
          return {
            "message": "I cannot rank candidates because one or more uploaded CVs were empty. Please ensure all files are complete before submitting. If you need help with the upload process, feel free to ask!"
          }

        filename = file.filename
        with open(f"/tmp/{filename}", "wb") as f:
            f.write(content)

        try:
            text = textract.process(f"/tmp/{filename}").decode("utf-8")
        except Exception as e:
            text = f"[ERROR reading {filename}]: {str(e)}"

        extracted_cvs.append(f"{filename}:\n{text}")

    prompt = build_hr_prompt(job, extracted_cvs)
    ai_response = query_ollama(prompt)
    result = parse_ranked_output(ai_response)
    return {"ranking": result}

def build_hr_prompt(job: str, cvs: List[str]) -> str:
    prompt = (
        "You are an HR recruiter.\n"
        "Given the job description and the extracted CVs, rank the candidates from best to worst based on relevance to the job.\n\n"
        "FORMAT:\n"
        "- If **at least one** CV is relevant, respond in this EXACT format (no markdown, no code blocks):\n"
        "RANKING:\n"
        "1. Full Name (Filename.pdf or .docx) - Reason\n"
        "2. Full Name (Filename.pdf or .docx) - Reason\n"
        "3. Full Name (Filename.pdf or .docx) - Reason\n\n"
        "- If **none** of the CVs are relevant to the job, respond ONLY with this line:\n"
        "\"None of the uploaded CVs are relevant to the job description. Please upload more suitable candidates.\"\n\n"
        "Do not include any other text. No explanation. No <think>. No extra formatting.\n\n"
        f"Job Description:\n{job}\n\n"
        "CVs:\n"
    )

    for i, cv in enumerate(cvs, 1):
        prompt += f"{i}. {cv}\n"

    prompt += "\nNow return your response."
    return prompt


API_KEY = "Bearer sk-879e7295d91041a39fee0152a12581d8"
API_URL = "http://192.168.2.19:3000/api/chat/completions"

def query_ollama(prompt: str) -> str:
    url = API_URL
    payload = {
        "model": "deepseek-r1:8b",
        "messages": [
            {
                "role": "user",
                "content": prompt
            }
        ]
    }
    headers = {
        "Authorization": API_KEY,
        "Content-Type": "application/json"
    }
    try:
        response = requests.post(url, json=payload, headers=headers)
        response.raise_for_status()
        data = response.json()
        return data.get("choices", [{}])[0].get("message", {}).get("content", "No content")

    except Exception as e:
        return f"Error querying Ollama: {str(e)}"

def parse_ranked_output(ai_output: str):
    lines = ai_output.strip().splitlines()
    ranking_section = False
    parsed_ranking = []

    for line in lines:
        stripped = line.strip()
        if stripped.lower().startswith("none of the uploaded cvs are relevant"):
            return {
                "message": stripped
            }

        if stripped.startswith("RANKING:"):
            ranking_section = True
            continue

        if ranking_section and re.match(r"^\d+\.", stripped):
            match = re.match(r"(\d+)\.\s+(.*?)\s+\((.*?)\)\s+-\s+(.*)", stripped)
            if match:
                parsed_ranking.append({
                    "rank": int(match.group(1)),
                    "name": match.group(2).strip(),
                    "filename": match.group(3).strip(),
                    "reason": match.group(4).strip()
                })

    return {"ranking": parsed_ranking}
