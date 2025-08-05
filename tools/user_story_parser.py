import re
from typing import List
from pydantic import BaseModel, Field

class UserStoryData(BaseModel):
    description: str = Field(..., description="Main user story description")
    acceptance_criteria: List[str] = Field(..., description="List of acceptance criteria")
    stakeholder: str = Field(default="", description="Who is the user (As a...)")
    goal: str = Field(default="", description="What they want (I want...)")
    benefit: str = Field(default="", description="Why they want it (So that...)")

class UserStoryParser:
    def __init__(self):
        self.story_pattern = r"As a (.+?), I (?:would like|want) (.+?)(?:so that|in order to|because) (.+?)(?:\.|$)"
        self.criteria_patterns = [
            r"(?:Acceptance Criteria|AC|Criteria)[\s:]*(.+?)(?=\n\n|\nAdditional|\nNote:|\Z)",
            r"Given (.+?) When (.+?) Then (.+?)(?:\.|$)",
            r"(?:We have|The system|It should|Must|Should) (.+?)(?:\.|$)"
        ]
    
    def parse_user_story(self, user_story_text: str) -> UserStoryData:
        """Parse user story text into structured data"""
        
        # Extract stakeholder, goal, and benefit
        story_match = re.search(self.story_pattern, user_story_text, re.IGNORECASE | re.DOTALL)
        stakeholder = story_match.group(1).strip() if story_match else ""
        goal = story_match.group(2).strip() if story_match else ""
        benefit = story_match.group(3).strip() if story_match else ""
        
        # Extract description
        description_lines = []
        lines = user_story_text.split('\n')
        in_description = False
        
        for line in lines:
            line = line.strip()
            if line.lower().startswith('description'):
                in_description = True
                continue
            elif line.lower().startswith('acceptance criteria'):
                break
            elif in_description and line:
                description_lines.append(line)
        
        description = ' '.join(description_lines)
        
        # Extract acceptance criteria
        acceptance_criteria = self._extract_acceptance_criteria(user_story_text)
        
        return UserStoryData(
            description=description,
            acceptance_criteria=acceptance_criteria,
            stakeholder=stakeholder,
            goal=goal,
            benefit=benefit
        )
    
    def _extract_acceptance_criteria(self, text: str) -> List[str]:
        """Extract acceptance criteria from text"""
        criteria = []
        
        # Look for acceptance criteria section
        ac_section = re.search(r'Acceptance Criteria(.+?)(?=\n\n|\nNote:|\nAdditional|\Z)', 
                              text, re.IGNORECASE | re.DOTALL)
        
        if ac_section:
            ac_text = ac_section.group(1)
            
            # Split by bullet points or numbered items
            items = re.split(r'\n\s*(?:[-•*]|\d+\.)\s*', ac_text)
            
            for item in items:
                item = item.strip()
                if item and len(item) > 10:  # Filter out very short items
                    criteria.append(item)
        
        return criteria