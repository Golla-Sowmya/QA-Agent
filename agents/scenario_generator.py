from langchain_core.prompts import ChatPromptTemplate
from langchain_openai import AzureChatOpenAI
from langchain_core.output_parsers import PydanticOutputParser
from pydantic import BaseModel, Field
from typing import List
from utils.state_manager import TestGenerationState

class TestScenario(BaseModel):
    scenario_id: str = Field(..., description="Unique scenario identifier")
    title: str = Field(..., description="Test scenario title")
    type: str = Field(..., description="Positive, Negative, or Edge Case")
    criticality: str = Field(..., description="High, Medium, or Low")
    description: str = Field(..., description="Detailed scenario description") 
    preconditions: List[str] = Field(..., description="Prerequisites for this scenario")
    test_data_requirements: List[str] = Field(..., description="Required test data")
    expected_outcome: str = Field(..., description="Expected result")

class TestScenarios(BaseModel):
    scenarios: List[TestScenario] = Field(..., description="List of test scenarios")

class ScenarioGeneratorAgent:
    def __init__(self, llm: AzureChatOpenAI):
        self.llm = llm
        self.parser = PydanticOutputParser(pydantic_object=TestScenarios)
        self.prompt = ChatPromptTemplate.from_messages([
            ("system", """You are a test scenario designer specializing in comprehensive 
            functional test coverage. Generate diverse test scenarios covering positive, 
            negative, and edge cases with appropriate criticality levels."""),
            ("human", """Generate {number_of_test_cases} test scenarios based on:
            
            User Story: {user_story}
            Domain Analysis: {domain_analysis}
            Additional Requirements: {additional_requirements}
            
            Create scenarios that cover:
            1. **Positive Scenarios**: Happy path flows with valid data
            2. **Negative Scenarios**: Error conditions, invalid inputs, system failures
            3. **Edge Cases**: Boundary conditions, unusual but valid scenarios
            4. **Security Scenarios**: Authentication, authorization, data protection
            5. **Integration Scenarios**: System-to-system communication failures
            
            For each scenario, assign criticality:
            - **High**: Core business functionality, data integrity, security
            - **Medium**: Important features, user experience, performance
            - **Low**: Nice-to-have features, cosmetic issues
            
            Ensure scenarios are:
            - Non-repetitive and unique
            - Realistic and testable
            - Cover different customer types (Residential/Commercial)
            - Include various order states and device configurations
            
            {format_instructions}
            
            Scenarios:""")
        ])
    
    async def generate_scenarios(self, state: TestGenerationState) -> TestGenerationState:
        """Generate comprehensive test scenarios"""
        
        chain = self.prompt | self.llm | self.parser
        
        scenarios = await chain.ainvoke({
            'user_story': state['user_story'],
            'domain_analysis': state['domain_analysis'],
            'additional_requirements': state['additional_requirements'],
            'number_of_test_cases': state['number_of_test_cases'],
            'format_instructions': self.parser.get_format_instructions()
        })
        
        return {
            **state,
            'test_scenarios': [scenario.model_dump() for scenario in scenarios.scenarios]
        }