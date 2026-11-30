from app.ai.provider import OpenAICompatibleLLMProvider, RoleGenerationInput
import json

prov = OpenAICompatibleLLMProvider(api_key='ollama-local', base_url='http://127.0.0.1:11434/v1', model='qwen2.5:1.5b')
payload = RoleGenerationInput(job_role='Embedded Systems Rust Engineer', domain='Engineering', industry='Hardware & Embedded Systems', allow_unverified_proposals=True)

role_title = payload.job_role
inferred_seniority = payload.experience_level or 'Mid-Level'
user_data = {
    'job_role': role_title,
    'domain': payload.domain or 'General Operations',
    'industry': payload.industry or 'Cross-Industry',
    'geography': payload.geography,
    'experience_level': payload.experience_level,
    'seniority': payload.seniority or inferred_seniority,
    'tech_stacks': payload.tech_stacks,
    'evidence_skills': payload.evidence_skills,
    'reference_frameworks': payload.reference_frameworks,
    'allow_unverified_proposals': payload.allow_unverified_proposals,
}
user_prompt = json.dumps(user_data)
system_prompt = (
    "Classify the input job_role by meaning. A new or uncommon job title is valid when it describes recognisable work. "
    "The title can be valid without a catalog match or evidence. Reject gibberish, non-job concepts, and meaningless titles. "
    'Return one JSON object: {"is_valid_occupation":true,"canonical_role":"...","domain":"...","industry":"...","skills":[{"skill_name":"...","skill_category":"...","definition":"...","required_proficiency":3}]}. '
    "Cover the occupation's responsibilities with distinct, domain-relevant competencies. Avoid generic soft skills. "
    "You must generate at least 5 to 8 distinct core competencies in the skills list. "
    "Keep each definition concise. "
    "required_proficiency must be an integer 1..5 (1 Awareness, 2 Foundational, 3 Competent, 4 Advanced, 5 Expert) matching seniority. "
    "Use evidence_skills when present. References supply terminology only. Without evidence, propose skills only if allow_unverified_proposals=true. "
    "All proposals need human review. Never assert sources, citations, counts, percentages, or approvals. "
    "For a valid role use is_valid_occupation=true and keep the requested title. "
    "For an invalid role use is_valid_occupation=false and skills:[]."
)
res = prov._call_chat_completions(system_prompt, user_prompt)
print("res skills count:", len(res.get("skills", [])))
print("skills:", [s.get("skill_name") for s in res.get("skills", [])])
