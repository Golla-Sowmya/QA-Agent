import os
import asyncio
from typing import Dict
from dotenv import load_dotenv

# Updated LangGraph imports
from langgraph.graph import StateGraph, START, END
from langchain_openai import AzureChatOpenAI

from agents.domain_expert import DomainExpertAgent
from agents.scenario_generator import ScenarioGeneratorAgent
from agents.test_generator import TestGeneratorAgent
from agents.validator import ValidatorAgent
from tools.user_story_parser import UserStoryParser
from utils.state_manager import TestGenerationState

load_dotenv()

class TestCaseGenerationWorkflow:
    def __init__(self):
        self.llm = AzureChatOpenAI(
            azure_endpoint=os.getenv("AZURE_OPENAI_API_BASE"),
            api_key=os.getenv("AZURE_OPENAI_API_KEY"),
            api_version=os.getenv("AZURE_OPENAI_API_VERSION"),
            deployment_name=os.getenv("AZURE_OPENAI_LLM_MODEL_DEPLOYMENT"),
            model_name=os.getenv("AZURE_OPENAI_LLM_MODEL"),
            temperature=0.0
        )
        
        # Initialize agents
        self.domain_expert = DomainExpertAgent(self.llm)
        self.scenario_generator = ScenarioGeneratorAgent(self.llm)
        self.test_generator = TestGeneratorAgent(self.llm)
        self.validator = ValidatorAgent(self.llm)
        
        # Initialize tools
        self.story_parser = UserStoryParser()
        
        # Build workflow
        self.workflow = self._build_workflow()
    
    def _build_workflow(self):
        """Build the LangGraph workflow using StateGraph"""
        # Create StateGraph with our state schema
        builder = StateGraph(TestGenerationState)
        
        # Add nodes
        builder.add_node("analyze_story", self.domain_expert.analyze_user_story)
        builder.add_node("generate_scenarios", self.scenario_generator.generate_scenarios)
        builder.add_node("generate_test_case", self.test_generator.generate_detailed_test_case)
        builder.add_node("validate_tests", self.validator.validate_all_test_cases)
        builder.add_node("finalize_output", self.validator.finalize_test_output)
        builder.add_node("handle_error", self._handle_error)
        
        # Add edges
        builder.add_edge(START, "analyze_story")
        builder.add_edge("analyze_story", "generate_scenarios")
        builder.add_edge("generate_scenarios", "generate_test_case")
        
        # Conditional edges for test generation loop
        builder.add_conditional_edges(
            "generate_test_case",
            self._decide_next_action,
            {
                "continue_generation": "generate_test_case",
                "validate": "validate_tests",
                "error": "handle_error"
            }
        )
        
        builder.add_edge("validate_tests", "finalize_output")
        builder.add_edge("finalize_output", END)
        builder.add_edge("handle_error", END)
        
        # Compile the graph
        return builder.compile()
    
    def _decide_next_action(self, state: TestGenerationState) -> str:
        """Decide next action based on current state"""
        if state.get('error_message'):
            return "error"
        elif state['current_test_index'] >= len(state['test_scenarios']):
            return "validate"
        else:
            return "continue_generation"
    
    async def _handle_error(self, state: TestGenerationState) -> TestGenerationState:
        """Handle errors in the workflow"""
        return {
            **state,
            'final_output': f"Error occurred: {state.get('error_message', 'Unknown error')}"
        }
    
    async def generate_test_cases_from_user_story(
        self, 
        user_story: str, 
        additional_requirements: str, 
        number_of_test_cases: int
    ) -> Dict:
        """Generate test cases from user story"""
        
        # Parse user story
        parsed_story = self.story_parser.parse_user_story(user_story)
        
        # Initialize state
        initial_state = TestGenerationState(
            messages=[],
            user_story=parsed_story.description,
            acceptance_criteria=parsed_story.acceptance_criteria,
            additional_requirements=additional_requirements,
            number_of_test_cases=number_of_test_cases,
            domain_analysis='',
            test_scenarios=[],
            current_test_index=0,
            generated_test_cases=[],
            validation_results={},
            final_output='',
            error_message=None
        )
        
        # Run workflow
        try:
            result = await self.workflow.ainvoke(initial_state)
            return {
                'status': 'success',
                'test_cases': result['generated_test_cases'],
                'final_output': result['final_output']
            }
        except Exception as e:
            return {
                'status': 'failed',
                'error': str(e)
            }

# Usage example
async def main():
    user_story = """Description
    
    As a Development Manager, I would like a process built where the eero association process can retrieve Orders and enable the Cable One to eero association (account to device) for the device.
    
    Acceptance Criteria
    
    We have provided a way for the eero association process to pick up orders that have eero equipment added to them
    the eero device(s) for the given Customer is (are) associated in the eero cloud
    eero device Serial Number(s) is (are) associated to the Customer AccountID
    the ACP AccountID is captured in eero cloud as the "Partner Account ID"
    if it's a new Customer, the Customer account is created in eero cloud
    the Customer type (Residential or Commercial (Business)) is correctly populated in eero cloud"""
    
    additional_req = "Generate functional test cases with non-repetitive, Positive and Negative Scenarios, including criticality levels."
    no_of_testcases = 5
    
    generator = TestCaseGenerationWorkflow()
    result = await generator.generate_test_cases_from_user_story(
        user_story, additional_req, no_of_testcases
    )
    
    if result['status'] == 'success':
        print("✅ Test Cases Generated Successfully!")
        print(f"\nGenerated {len(result['test_cases'])} test cases:")
        
        for i, test_case in enumerate(result['test_cases'], 1):
            print(f"\n{i}. {test_case['title']} ({test_case['type']} - {test_case['criticality']})")
        
        print(f"\n{result['final_output']}")
    else:
        print(f"❌ Error: {result['error']}")

if __name__ == "__main__":
    asyncio.run(main())