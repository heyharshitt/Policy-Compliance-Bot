import json
import re
from pathlib import Path

from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from langchain_community.document_loaders import Docx2txtLoader

from policy_compliance_assistant.app.config.settings import RAW_DATA_PATH


# ----------------------------
# LLM
# ----------------------------

llm = ChatOpenAI(model="gpt-4o-mini", temperature=0.3)


# ----------------------------
# Prompt
# ----------------------------

PROMPT = ChatPromptTemplate.from_template("""
You are generating evaluation questions for a policy compliance system.

Given the following policy content:

{content}

Generate 3 high-quality QA pairs in STRICT JSON format:

[
  {{
    "query": "...",
    "expected_output": "...",
    "expected_decision": "ALLOWED | NOT_ALLOWED | CONDITIONALLY_ALLOWED",
    "relevant_policies": ["{source}"]
  }}
]

Rules:
- Questions should be realistic employee questions
- Answers must be factual and grounded in the content
- Do NOT hallucinate policies
- Output ONLY JSON (no explanation, no markdown)
""")


# ----------------------------
# DOCX Loader
# ----------------------------

def load_docx(file_path: Path) -> str:
    loader = Docx2txtLoader(str(file_path))
    docs = loader.load()

    if not docs:
        return ""

    return docs[0].page_content


# ----------------------------
# Safe JSON Parser
# ----------------------------

def safe_json_parse(text: str):
    try:
        return json.loads(text)
    except:
        match = re.search(r"\[.*\]", text, re.DOTALL)
        if match:
            return json.loads(match.group())
        raise ValueError("Invalid JSON from LLM")


# ----------------------------
# Generation Logic
# ----------------------------

def generate_from_file(file_path: Path):

    content = load_docx(file_path)

    if not content:
        raise ValueError("Empty document")

    # truncate to avoid token overflow
    content = content[:2500]

    prompt = PROMPT.format(
        content=content,
        source=file_path.name
    )

    response = llm.invoke(prompt)

    return response.content


# ----------------------------
# Main Runner
# ----------------------------

def main():
    data_dir = Path(RAW_DATA_PATH)
    output = []

    for file in data_dir.glob("*.docx"):
        try:
            print(f"Processing: {file.name}")

            result = generate_from_file(file)
            parsed = safe_json_parse(result)

            output.extend(parsed)

        except Exception as e:
            print(f"Error processing {file.name}: {e}")

    # save dataset
    with open("policy_qa_dataset.json", "w") as f:
        json.dump(output, f, indent=2)

    print(f"\n✅ Dataset generated with {len(output)} samples")


if __name__ == "__main__":
    main()