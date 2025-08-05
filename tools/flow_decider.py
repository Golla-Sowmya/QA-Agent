from langchain_core.tools import tool
from typing import Dict

class FlowDecider:
    
    @tool
    def decide_next_step(self, current_state: Dict) -> str:
        """Decide the next step in the test generation flow"""
        current_step = current_state.get('current_step_index', 0)
        total_steps = current_state.get('total_steps', 0)
        has_error = current_state.get('error_message') is not None
        
        if has_error:
            return "handle_error"
        elif current_step >= total_steps:
            return "validate_and_finalize"
        elif current_state.get('domain_analysis') is None:
            return "domain_analysis"
        elif current_state.get('flow_design') is None:
            return "flow_design" 
        else:
            return "generate_next_step"
    
    @tool
    def validate_flow_completeness(self, generated_steps: list) -> Dict:
        """Validate if the generated flow is complete"""
        issues = []
        
        # Check if first step is navigation/setup
        if generated_steps and not any(word in generated_steps[0].get('action', '').lower() 
                                     for word in ['navigate', 'open', 'access', 'login']):
            issues.append("First step should be navigation or system access")
        
        # Check if last step is validation/assertion
        if generated_steps and not any(word in generated_steps[-1].get('action', '').lower()
                                     for word in ['verify', 'validate', 'assert', 'expect', 'confirm']):
            issues.append("Last step should be validation or assertion")
        
        # Check for missing URLs in steps that require them
        for i, step in enumerate(generated_steps):
            if any(word in step.get('action', '').lower() for word in ['navigate', 'go to', 'open']):
                if not any(word in step.get('action', '') for word in ['http', 'www', 'URL']):
                    issues.append(f"Step {i+1} requires URL specification")
        
        return {
            'is_complete': len(issues) == 0,
            'issues': issues,
            'total_steps': len(generated_steps)
        }