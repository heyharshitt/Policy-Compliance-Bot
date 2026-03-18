import json

from policy_compliance_assistant.app.graph.graph import policy_compliance_graph
from policy_compliance_assistant.app.evaluation.deepeval_runner import run_evaluation


def run():

    with open("policy_qa_dataset.json") as f:
        dataset = json.load(f)

    results = []

    for idx, sample in enumerate(dataset):

        state = {
            "user_query": sample["query"]
        }

        response = policy_compliance_graph.invoke(state)

        final = response["final_response"]

        eval_result = run_evaluation(
            query=sample["query"],
            response=final.answer,
            contexts=[],  # optional for offline
            expected_output=sample["expected_output"]
        )

        results.append({
            "id": sample.get("id", f"sample_{idx}"),
            "evaluation": eval_result
        })

    print(results)


if __name__ == "__main__":
    run()