from neo4j import GraphDatabase
from langchain_openai import ChatOpenAI

class GraphSearcher:
    def __init__(self, api_key, neo4j_uri="bolt://localhost:"):
        self.driver = GraphDatabase.driver(neo4j_uri, auth=("neo4j", "passwordxxx"))
        self.llm = ChatOpenAI(
            model="deepseek-chat", 
            openai_api_key=api_key,
            openai_api_base="https://api.deepseek.com",
            temperature=0.7
        )

    # 
    def search_graph(self, entity_name):
        with self.driver.session() as session:
            # 
            query = """
            MATCH (e:Entity)-[r]->(target)
            WHERE e.name CONTAINS $name
            RETURN e.name as s, type(r) as rel, r.description as desc, target.name as t
            LIMIT 20
            """
            result = session.run(query, name=entity_name)
            # 
            return [f"{rec['s']} --{rec['rel']}--> {rec['t']} (Context: {rec['desc']})" for rec in result]
    def ask(self, question):
                
        knowledge_context = self.search_graph("") 
        context_str = "\n".join(knowledge_context)

        prompt = f"""
        You are a literary expert. Answer the question based ONLY on the provided Knowledge Graph Triples.
        If the information is not in the triples, say you don't know.
        Strictly answer based on the provided context. If the information is missing from the Knowledge Graph, 
        state that the character has not appeared in the current database yet.

        KNOWLEDGE GRAPH:
        {context_str}

        QUESTION:
        {question}
        """
        
        response = self.llm.invoke(prompt)
        return response.content

    def close(self):
        self.driver.close()