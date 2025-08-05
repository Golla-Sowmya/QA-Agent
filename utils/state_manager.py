from typing_extensions import TypedDict
from typing import Annotated, List, Dict, Optional
from langchain_core.messages import AnyMessage

class TestGenerationState(TypedDict):
    messages: Annotated[List[AnyMessage], "Conversation messages"]
    user_story: Annotated[str, "User story description"]
    acceptance_criteria: Annotated[List[str], "Acceptance criteria from user story"]
    additional_requirements: Annotated[str, "Additional requirements like positive/negative scenarios"]
    number_of_test_cases: Annotated[int, "Number of test cases to generate"]
    domain_analysis: Annotated[str, "Domain expert analysis"]
    test_scenarios: Annotated[List[Dict], "Generated test scenarios"]
    current_test_index: Annotated[int, "Current test case being processed"]
    generated_test_cases: Annotated[List[Dict], "Generated detailed test cases"]
    validation_results: Annotated[Dict, "Validation results"]
    final_output: Annotated[str, "Final formatted test cases"]
    error_message: Annotated[Optional[str], "Error message if any"]