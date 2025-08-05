import asyncio
import os
from main import TestCaseGenerationWorkflow

async def generate_eero_test_cases():
    user_story = """Description
    
    As a Development Manager, I would like a process built where the eero association process can retrieve Orders and enable the Cable One to eero association (account to device) for the device.
    
    Acceptance Criteria
    
    We have provided a way for the eero association process to pick up orders that have eero equipment added to them
    the eero device(s) for the given Customer is (are) associated in the eero cloud
    eero device Serial Number(s) is (are) associated to the Customer AccountID
    the ACP AccountID is captured in eero cloud as the "Partner Account ID"
    if it's a new Customer, the Customer account is created in eero cloud
    the Customer type (Residential or Commercial (Business)) is correctly populated in eero cloud
    (Note: this story only places ready-to-consume messages in the "eero queue". The PSE team will update the existing Sparklight eero provisioning process, to pick up these messages and perform the actual interactions with the eero Partner API. See stories under Feature 22356 in PSE DevOps : #22356)."""
    
    additional_req = "Generate functional test cases with non-repetitive, Positive and Negative Scenarios, including criticality levels."
    no_of_testcases = 5
    
    print("🚀 Starting Test Case Generation...")
    print(f"📝 Generating {no_of_testcases} test cases")
    
    try:
        generator = TestCaseGenerationWorkflow()
        result = await generator.generate_test_cases_from_user_story(
            user_story, additional_req, no_of_testcases
        )
        
        if result['status'] == 'success':
            print("✅ Test Cases Generated Successfully!")
            
            # Ensure output directory exists
            os.makedirs('output', exist_ok=True)
            
            # Save to file
            with open('output/generated_test_cases.md', 'w', encoding='utf-8') as f:
                f.write(result['final_output'])
            
            print("📁 Test cases saved to: output/generated_test_cases.md")
            
            # Display summary
            for i, test_case in enumerate(result['test_cases'], 1):
                print(f"{i}. {test_case['title']} ({test_case['type']} - {test_case['criticality']})")
                
        else:
            print(f"❌ Error: {result['error']}")
            
    except Exception as e:
        print(f"❌ Unexpected error: {str(e)}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(generate_eero_test_cases())