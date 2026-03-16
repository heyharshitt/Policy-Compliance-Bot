# file for raw testing of modules.

from policy_compliance_assistant.app.retrieval.hybrid_search import HybridSearch

retriever = HybridSearch()

results = retriever.retrieve(
    "If I accidentally see data that does not belong to my project, should I report it?",
    k=5
)

for r in results:
    print(r.metadata["policy_name"])
    print(r.page_content)
    print("------")