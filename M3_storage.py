from neo4j import GraphDatabase

class Neo4jConnector:
    def __init__(self, uri="bolt://localhost:", user="neo4j", password="passwordxxx"):
        self.driver = GraphDatabase.driver(uri, auth=(user, password))

    def save_triples(self, triples):
        with self.driver.session() as session:
            for t in triples:
                #
                # 
                query = """
                MERGE (a:Entity {name: $h_name}) SET a.type = $h_type
                MERGE (b:Entity {name: $t_name}) SET b.type = $t_type
               
                MERGE (a)-[r:RELATION {type: $rel}]->(b)
                SET r.description = $desc
                """
                session.run(query, h_name=t['head'], h_type=t['head_type'],
                            t_name=t['tail'], t_type=t['tail_type'], rel=t['relation'],
                            desc=t.get('description', 'No context'))
    
    def close(self):
        self.driver.close()