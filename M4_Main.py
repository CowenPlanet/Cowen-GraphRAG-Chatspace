import os
import logging
import time
from M1_Data_Ingestion import TextProcessor
from M2_Extraction import ExtractionEngine
from M3_storage import Neo4jConnector


def run_full_project():
    # 1. 
    DEEPSEEK_KEY = ""
    FILE_PATH = os.path.join("Books", "Pride and Prejudice.txt")

    # 2. 
    processor = TextProcessor(chunk_size=1200, chunk_overlap=200) 
    extractor = ExtractionEngine(api_key=DEEPSEEK_KEY)
    db = Neo4jConnector() 

    # 3. 
   
    chunks = processor.process_text(FILE_PATH)
    print(f"✅ well done， {len(chunks)} chunks we get. ")

    # 4. 
    
    
    #for i, chunk in enumerate(chunks):
    # 测试前100个 the first 100 chunks for test
    for i, chunk in enumerate(chunks[:20]):    
        try:
            #print(f"正在处理 [{i+1}/{len(chunks)}]...")
            print(f"Processing [{i+1}/20]...")
            # 提取三元组
            triples = extractor.extract_graph_triples(chunk["text"])
            # 存入图数据库
            if triples:
                db.save_triples(triples)
            
            # 
            time.sleep(0.5) 
            
        except Exception as e:
            print(f"❌ 片段 {i} 处理出错: {e}")
            continue

    db.close()
    print("\n🐋 perfect! Well Done!")

if __name__ == "__main__":
    run_full_project()