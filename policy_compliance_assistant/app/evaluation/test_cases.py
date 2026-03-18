from deepeval.test_case import LLMTestCase

def build_test_case(query: str, response: str, contexts: list[str]):
    return LLMTestCase(
        input=query,
        actual_output=response,
        retrieval_context=contexts
    )