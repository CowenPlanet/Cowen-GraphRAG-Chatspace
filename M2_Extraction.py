import json
import logging
from langchain_openai import ChatOpenAI

class ExtractionEngine:
    def __init__(self, api_key, base_url="https://api.deepseek.com"):
        
        self.llm = ChatOpenAI(
            model="deepseek-chat", 
            openai_api_key=api_key,
            openai_api_base=base_url,
            temperature=0  
        )

    def extract_graph_triples(self, text_chunk):
        """将文本转化为结构化三元组"""
        prompt = f"""
        You are an expert literary analyst specializing in Regency-era social dynamics. 
        Extract a high-fidelity knowledge graph from this fragment of "Pride and Prejudice".

        ### RULES:
        1. **Granular Relations**: Do NOT use vague terms like "RELATION" or "KNOWS". Use specific verbs: 
        - Social: "intends_to_visit", "discusses_with", "introduces_to", "gossips_about".
        - Emotional/Intention: "wishes_to_marry", "dislikes", "admires", "schemes_for".
        - Familial: "father_of", "younger_sister_of".
        2. **Contextual Enrichment**: The "description" field MUST contain the specific *reason* or *motivation* found in the text (e.g., "to secure a wealthy husband for her daughters").
        3. **Entity Consistency**: Use full names where possible (e.g., "Mrs. Bennet" instead of "she").

        ### OUTPUT FORMAT (Strict JSON):
        [
        {{
            "head": "Subject Entity",
            "head_type": "Person/Location/Object",
            "relation": "specific_verb_or_status",
            "tail": "Object Entity",
            "tail_type": "Person/Location/Object",
            "description": "Short explanation of WHY this relation exists in this context"
        }}
        ]

        ### TEXT TO ANALYZE:
        {text_chunk}
        """
        
        try:
            response = self.llm.invoke(prompt)
            content = response.content.strip()
            
            # 
            if "```json" in content:
                content = content.split("```json")[1].split("```")[0].strip()
            elif "```" in content:
                content = content.split("```")[1].split("```")[0].strip()
                
            return json.loads(content)
        except Exception as e:
            logging.error(f"DeepSeek extracted error: {e}")
            return []