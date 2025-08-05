from langchain_core.prompts import ChatPromptTemplate
from langchain_openai import AzureChatOpenAI
from utils.state_manager import TestGenerationState

class TestGeneratorAgent:
    def __init__(self, llm: AzureChatOpenAI):
        self.llm = llm
        self.prompt = ChatPromptTemplate.from_messages([
            ("system", """You are a test case generator specializing in detailed, 
            step-by-step functional test cases. Generate comprehensive test cases 
            with 15-25 detailed steps each."""),
            ("human", """Generate a detailed functional test case based on:
            
            Scenario: {scenario_title}
            Type: {scenario_type}
            Criticality: {scenario_criticality}
            Description: {scenario_description}
            Preconditions: {preconditions}
            Expected Outcome: {expected_outcome}
            
            Domain Context: {domain_analysis}
            
            Generate a test case with:
            1. **Test Case ID and Title**
            2. **Objective**: Clear test purpose
            3. **Prerequisites**: Detailed setup requirements
            4. **Test Data**: Specific data needed
            5. **Detailed Test Steps (15-25 steps)**:
               - Each step should be specific and actionable
               - Include system interactions, API calls, UI actions
               - Specify exact URLs, field names, expected values
               - Include validation points throughout
            6. **Expected Results**: For each major step
            7. **Post-conditions**: System state after test
            8. **Cleanup Steps**: How to reset the system
            
            Focus on:
            - eero device association process
            - Order retrieval and processing
            - Customer account creation/updates
            - Partner Account ID management
            - Customer type validation (Residential/Commercial)
            - Queue message verification
            - Error handling and validation
            
            Test Case:""")
        ])
    
    async def generate_detailed_test_case(self, state: TestGenerationState) -> TestGenerationState:
        """Generate detailed test case from scenario"""
        
        current_index = state['current_test_index']
        scenario = state['test_scenarios'][current_index]
        
        chain = self.prompt | self.llm
        
        test_case = await chain.ainvoke({
            'scenario_title': scenario['title'],
            'scenario_type': scenario['type'],
            'scenario_criticality': scenario['criticality'],
            'scenario_description': scenario['description'],
            'preconditions': '\n'.join(scenario['preconditions']),
            'expected_outcome': scenario['expected_outcome'],
            'domain_analysis': state['domain_analysis']
        })
        
        generated_test = {
            'scenario_id': scenario['scenario_id'],
            'title': scenario['title'],
            'type': scenario['type'],
            'criticality': scenario['criticality'],
            'detailed_steps': test_case.content
        }
        
        updated_tests = state.get('generated_test_cases', []) + [generated_test]
        
        return {
            **state,
            'generated_test_cases': updated_tests,
            'current_test_index': current_index + 1
        }