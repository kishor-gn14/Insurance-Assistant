from typing import List, Dict

class SemanticChunker:
    """
    Paragraph-aware chunker with metadata tagging.
    Splits on double-newlines, respects a max word budget per chunk.
    """

    def __init__(self, chunk_size: int = 300):
        self.chunk_size = chunk_size

    def chunk(self, text: str, title: str,
              policy_type: str, category: str) -> List[Dict]:
        paragraphs = [p.strip() for p in text.split("\n\n") if p.strip()]
        chunks: List[Dict] = []
        current = ""

        for para in paragraphs:
            words_current = len(current.split())
            words_para    = len(para.split())

            if words_current + words_para < self.chunk_size:
                current = (current + " " + para).strip()
            else:
                if current:
                    chunks.append(self._make_chunk(current, title, policy_type, category))
                current = para

        if current:
            chunks.append(self._make_chunk(current, title, policy_type, category))

        return chunks

    @staticmethod
    def _make_chunk(text: str, title: str,
                    policy_type: str, category: str) -> Dict:
        return {
            "text": text,
            "title": title,
            "policy_type": policy_type,
            "category": category
        }