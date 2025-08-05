from langchain_core.prompts import ChatPromptTemplate
from langchain_openai import AzureChatOpenAI
from langchain.output_parsers import PydanticOutputParser
from pydantic import BaseModel, Field
from typing import List, Dict
from utils.state_manager import TestGenerationState

class FlowStep(BaseModel):
    sequence: int = Field(..., description="Step sequence number")
    category: str = Field(..., description="Step category (setup, action, validation)")
    description: str = Field(..., description="Step description")
    dependencies: List[int] = Field(default=[], description="Dependent step numbers")
    estimated_complexity: str = Field(..., description="Low/Medium/High complexity")

class FlowDesign(BaseModel):
    total_steps: int = Field(..., description="Total number of steps")
    steps: List[FlowStep] = Field(..., description="Detailed step flow")
    critical_paths: List[str] = Field(..., description="Critical execution paths")

class FlowDesignerAgent:
    def __init__(self, llm: AzureChatOpenAI):
        self.llm = llm
        self.parser = PydanticOutputParser(pydantic_object=FlowDesign)
        self.prompt = ChatPromptTemplate.from_messages([
            ("system", """You are a test flow designer specializing in complex end-to-end test scenarios.
            Create detailed, sequential flow designs ensuring no steps are missed."""),
            ("human", """Design a comprehensive test flow based on:
            
            Domain Analysis: {domain_analysis}
            Original Steps: {original_steps}
            
            Create a detailed flow with 20-25 steps that includes:
            1. Prerequisites and setup steps
            2. Sequential action steps with clear dependencies
            3. Validation and verification steps
            4. Error handling considerations
            5. Cleanup steps if needed
            
            Ensure the flow is logical, complete, and follows the original intent.
            
            {format_instructions}
            
            Flow Design:""")
        ])
    
    async def design_test_flow(self, state: TestGenerationState) -> TestGenerationState:
        """Design detailed test flow based on domain analysis"""
        chain = self.prompt | self.llm | self.parser
        
        original_steps = [f"{step['step_number']}. {step['action']}" 
                         for step in state['source_test_case'].get('step_details', [])]
        
        flow_design = await chain.ainvoke({
            'domain_analysis': state['domain_analysis'],
            'original_steps': '\n'.join(original_steps),
            'format_instructions': self.parser.get_format_instructions()
        })
        
        return {
            **state,
            'flow_design': flow_design.dict()
        }