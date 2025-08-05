import re
from typing import List, Dict
from pydantic import BaseModel, Field

class TestCaseData(BaseModel):
    title: str = Field(..., description="Test case title")
    steps: List[Dict[str, str]] = Field(..., description="List of test steps with step number, action, and expected result")
    prerequisites: List[str] = Field(default=[], description="Prerequisites for the test case")
    urls: List[str] = Field(default=[], description="URLs mentioned in the test case")

class TestCaseFormatter:
    def __init__(self):
        self.test_cases = []
    
    def parse_test_cases_from_file(self, file_path: str) -> List[TestCaseData]:
        """Parse test cases from text file separated by ##"""
        with open(file_path, 'r', encoding='utf-8') as file:
            content = file.read()
        
        # Split by ## separators
        raw_test_cases = re.split(r'#{2,}', content)
        
        parsed_cases = []
        for raw_case in raw_test_cases:
            if raw_case.strip():
                parsed_case = self._parse_single_test_case(raw_case.strip())
                if parsed_case:
                    parsed_cases.append(parsed_case)
        
        return parsed_cases
    
    def _parse_single_test_case(self, raw_text: str) -> TestCaseData:
        """Parse a single test case from raw text"""
        lines = raw_text.split('\n')
        
        # Extract title (usually first non-empty line)
        title = ""
        for line in lines:
            if line.strip() and not line.strip().startswith(('1.', '2.', '3.')):
                title = line.strip()
                break
        
        # Extract steps with pattern: number. action -> Expected result
        steps = []
        prerequisites = []
        urls = []
        
        current_step = {}
        step_pattern = r'^(\d+)\.\s*(.+)'
        
        for line in lines:
            line = line.strip()
            if not line:
                continue
                
            # Check for step pattern
            step_match = re.match(step_pattern, line)
            if step_match:
                # Save previous step if exists
                if current_step:
                    steps.append(current_step)
                
                step_num = step_match.group(1)
                action = step_match.group(2)
                current_step = {
                    'step_number': step_num,
                    'action': action,
                    'expected_result': ''
                }
            
            # Check for Expected result pattern
            elif line.startswith('Expected result'):
                if current_step:
                    expected_result = line.replace('Expected result', '').strip()
                    current_step['expected_result'] = expected_result
            
            # Check for Prerequisites
            elif line.startswith('Prerequisite'):
                prerequisites.append(line.replace('Prerequisite:', '').strip())
            
            # Extract URLs
            url_matches = re.findall(r'https?://[^\s<>"{}|\\^`\[\]]+', line)
            urls.extend(url_matches)
        
        # Add the last step
        if current_step:
            steps.append(current_step)
        
        return TestCaseData(
            title=title,
            steps=steps,
            prerequisites=prerequisites,
            urls=list(set(urls))  # Remove duplicates
        )
    
    def format_for_generation(self, test_case: TestCaseData) -> Dict:
        """Format test case data for agent consumption"""
        return {
            'title': test_case.title,
            'total_steps': len(test_case.steps),
            'step_details': test_case.steps,
            'prerequisites': test_case.prerequisites,
            'urls': test_case.urls,
            'complexity': 'high' if len(test_case.steps) > 15 else 'medium'
        }