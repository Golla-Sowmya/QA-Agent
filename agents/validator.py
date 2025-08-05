from langchain_core.prompts import ChatPromptTemplate
from langchain_openai import AzureChatOpenAI
from utils.state_manager import TestGenerationState
from datetime import datetime

class ValidatorAgent:
    def __init__(self, llm: AzureChatOpenAI):
        self.llm = llm
        self.validation_prompt = ChatPromptTemplate.from_messages([
            ("system", """You are a test validation expert. Ensure generated test cases 
            are comprehensive, accurate, and follow testing best practices."""),
            ("human", """Validate these generated test cases:
            
            Original User Story: {user_story}
            Test Cases Generated: {test_cases_count}
            
            Test Cases:
            {test_cases}
            
            Validate for:
            1. Coverage of all acceptance criteria
            2. Appropriate mix of positive/negative scenarios
            3. Realistic and executable test steps
            4. Proper criticality assignment
            5. Non-repetitive scenarios
            6. Complete test data requirements
            7. Clear expected results
            
            Provide validation feedback and recommendations.
            
            Validation:""")
        ])
    
    async def validate_all_test_cases(self, state: TestGenerationState) -> TestGenerationState:
        """Validate all generated test cases"""
        
        chain = self.validation_prompt | self.llm
        
        test_cases_summary = "\n".join([
            f"TC-{i+1}: {tc['title']} ({tc['type']} - {tc['criticality']})" 
            for i, tc in enumerate(state['generated_test_cases'])
        ])
        
        validation = await chain.ainvoke({
            'user_story': state['user_story'],
            'test_cases_count': len(state['generated_test_cases']),
            'test_cases': test_cases_summary
        })
        
        return {
            **state,
            'validation_results': {
                'feedback': validation.content,
                'is_valid': True  # Can be enhanced with structured validation
            }
        }
    
    async def finalize_test_output(self, state: TestGenerationState) -> TestGenerationState:
        """Create final formatted output"""
        
        output_lines = [
            "# FUNCTIONAL TEST CASES",
            "=" * 50,
            f"**Generated from User Story**: {state['user_story'][:100]}...",
            f"**Total Test Cases**: {len(state['generated_test_cases'])}",
            f"**Generated on**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
            "",
            "## TEST CASES",
            ""
        ]
        
        for i, test_case in enumerate(state['generated_test_cases'], 1):
            output_lines.extend([
                f"### TC-{i:03d}: {test_case['title']}",
                f"**Type**: {test_case['type']}",
                f"**Criticality**: {test_case['criticality']}",
                "",
                test_case['detailed_steps'],
                "",
                "-" * 30,
                ""
            ])
        
        output_lines.extend([
            "## VALIDATION RESULTS",
            state['validation_results']['feedback']
        ])
        
        return {
            **state,
            'final_output': '\n'.join(output_lines)
        }