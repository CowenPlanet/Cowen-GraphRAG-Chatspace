import uuid
from langchain_text_splitters import RecursiveCharacterTextSplitter

class TextProcessor:
    def __init__(self, chunk_size=800, chunk_overlap=150):
        
        self.splitter = RecursiveCharacterTextSplitter(
            chunk_size=chunk_size,
            chunk_overlap=chunk_overlap,
            separators=["\n\n", "\n", "。", "！", "？", " ", ""]
        )

    def process_text(self, file_path):
        with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
            content = f.read()
        
      
        texts = self.splitter.split_text(content)
        
        structured_chunks = []
        for i, text in enumerate(texts):
            structured_chunks.append({
                "chunk_id": str(uuid.uuid4()),
                "text": text,
                "metadata": {"index": i, "source": file_path}
            })
        return structured_chunks