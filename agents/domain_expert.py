from langchain_core.prompts import ChatPromptTemplate
from langchain_openai import AzureChatOpenAI
from utils.state_manager import TestGenerationState
import os
from dotenv import load_dotenv

load_dotenv()

class DomainExpertAgent:
    def __init__(self, llm: AzureChatOpenAI):
        self.llm = llm
        self.prompt = ChatPromptTemplate.from_messages([
            ("system", """You are a domain expert in eero provisioning, Cable One systems, 
            order processing, and customer account management. You specialize in analyzing 
            user stories and identifying comprehensive testing scenarios."""),
            ("human", """Analyze this user story for test case generation:
            
            User Story: {user_story}
            
            Acceptance Criteria:
            {acceptance_criteria}
            
            Additional Requirements: {additional_requirements}
            Number of Test Cases Needed: {number_of_test_cases}
            
            Provide analysis covering:
            1. Key system components and integrations involved
            2. Critical business flows and data transformations
            3. Potential failure points and edge cases
            4. Security and compliance considerations
            5. Performance and scalability aspects
            6. Different user types and scenarios (Residential vs Commercial)
            7. Positive and negative test scenarios to cover
            8. Risk assessment and criticality levels
            
            Analysis:""")
        ])
    
    async def analyze_user_story(self, state: TestGenerationState) -> TestGenerationState:
        """Analyze user story for comprehensive test coverage"""
        
        chain = self.prompt | self.llm
        analysis = await chain.ainvoke({
            'user_story': state['user_story'],
            'acceptance_criteria': '\n'.join([f"- {ac}" for ac in state['acceptance_criteria']]),
            'additional_requirements': state['additional_requirements'],
            'number_of_test_cases': state['number_of_test_cases']
        })
        
        return {
            **state,
            'domain_analysis': analysis.content
        }