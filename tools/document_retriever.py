import json
from typing import List, Dict
from langchain_core.tools import tool

class DocumentRetriever:
    def __init__(self, knowledge_base_path: str):
        with open(knowledge_base_path, 'r') as f:
            self.knowledge_base = json.load(f)
    
    @tool
    def retrieve_domain_knowledge(self, query: str) -> str:
        """Retrieve relevant domain knowledge based on query"""
        # Simple keyword matching - can be enhanced with embeddings
        relevant_docs = []
        keywords = query.lower().split()
        
        for doc in self.knowledge_base.get('documents', []):
            content = doc.get('content', '').lower()
            if any(keyword in content for keyword in keywords):
                relevant_docs.append(doc['content'])
        
        return '\n'.join(relevant_docs[:3])  # Return top 3 relevant docs
    
    @tool
    def get_system_urls(self, system_name: str) -> List[str]:
        """Get URLs for specific systems"""
        systems = self.knowledge_base.get('systems', {})
        return systems.get(system_name, {}).get('urls', [])
    
    @tool
    def get_expected_behaviors(self, component: str) -> Dict:
        """Get expected behaviors for system components"""
        behaviors = self.knowledge_base.get('expected_behaviors', {})
        return behaviors.get(component, {})