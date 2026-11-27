"""Read-only, real local HTTP error probes; never stop Ollama or alter settings."""
import json
from pathlib import Path
from fastapi.testclient import TestClient
from app.main import app
from app.ai.provider import OpenAICompatibleLLMProvider
from app.services import framework_generator

checks=[]
original=framework_generator.get_llm_provider
try:
    for name,base,model,expected in [
        ('real_connection_refused','http://127.0.0.1:59999/v1','qwen2.5:1.5b','ai_unavailable'),
        ('real_missing_model','http://127.0.0.1:11434/v1','nonexistent:latest','model_unavailable'),
    ]:
        framework_generator.get_llm_provider=lambda:OpenAICompatibleLLMProvider(api_key='',base_url=base,model=model,timeout=3,max_retries=1,max_tokens=512)
        with TestClient(app) as client:
            response=client.post('/api/v1/frameworks/generate',json={'job_role':'Subsea Acoustic Calibration Specialist'})
        body=response.json()
        checks.append(dict(name=name,result='PASS' if response.status_code==503 and body.get('code')==expected and 'offline provider' not in str(body.get('detail','')) else 'FAIL',http_status=response.status_code,payload=body))
    provider=OpenAICompatibleLLMProvider(api_key='',base_url='http://127.0.0.1:11434/v1',model='qwen2.5:1.5b',timeout=120,max_retries=1,max_tokens=512)
    response=provider.test_auth_and_minimal_response()
    checks.append(dict(name='real_minimal_without_credentials',result='PASS' if response['status_code']==200 and response['response_sample'] else 'FAIL',payload=response))
finally:
    framework_generator.get_llm_provider=original
path=Path(__file__).resolve().parents[2]/'backend/docs/reports/ollama-remediation-20261119/failure-probes.json'
path.write_text(json.dumps(checks,indent=2))
for item in checks:print(item['name'],item['result'],flush=True)
