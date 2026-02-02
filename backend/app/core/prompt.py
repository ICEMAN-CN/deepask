"""
Prompt Engineering Service
Manages templates, dynamic injection, and Few-Shot learning.
"""
from typing import List, Dict, Optional


class PromptService:
    """Service for building and managing RAG prompts"""
    
    def __init__(self):
        self.templates = {
            "default": """
You are a helpful AI assistant.
Use the following context to answer the user's question.

Context:
{context}

Question: {query}

Answer:
""",
            "book": """
You are a literary assistant.
Use the following book information to answer the user's question.

Context:
{context}

Question: {query}

Answer:
""",
            "legal": """
You are a legal assistant.
Use the following legal documents to provide accurate answers.

Context:
{context}

Question: {query}

Answer:
""",
            "inventory": """
You are a business assistant.
Use the following inventory data to answer.

Context:
{context}

Question: {query}

Answer:
"""
        }
    
    def build_prompt(
        self,
        template_name: str = "default",
        context: str,
        query: str,
        few_shots: Optional[List[Dict[str, str]]] = None,
        max_tokens: int = 2000
    ) -> str:
        """
        Build a prompt from template and variables
        
        Args:
            template_name: Name of the template (default, book, legal, inventory)
            context: Retrieved documents context (formatted)
            query: User question
            few_shots: Examples of Q&A for better accuracy
            max_tokens: Token limit for the model
            
        Returns:
            Formatted prompt string
        """
        template = self.templates.get(template_name, self.templates["default"])
        
        # Inject Context
        prompt = template.replace("{context}", context)
        
        # Inject Query
        prompt = prompt.replace("{query}", query)
        
        # Inject Few-Shot Examples (if provided)
        if few_shots:
            examples_block = "\n".join([f"Q: {ex['q']}\nA: {ex['a']}\n" for ex in few_shots[:3]])  # Max 3 shots
            prompt = prompt.replace("Answer:", f"\nExamples:\n{examples_block}\n\nAnswer:")
        
        # Add Token Limit Note
        prompt += f"\n\n(Keep answer under {max_tokens} tokens)"
        
        return prompt
    
    def format_context(
        self,
        documents: List[Dict],
        max_chars: int = 4000
    ) -> str:
        """
        Format retrieved documents into a context string
        
        Args:
            documents: List of document dicts (id, title, content, metadata)
            max_chars: Maximum characters for context (prevents overflow)
            
        Returns:
            Formatted context string
        """
        if not documents:
            return "No relevant documents found."
        
        context_parts = []
        current_length = 0
        
        for doc in documents:
            # Simple formatting
            doc_text = f"Document: {doc.get('title', 'Unknown')}\n"
            doc_text += f"Content: {doc.get('content', '')[:200]}...\n"
            
            # Check length limit
            if current_length + len(doc_text) > max_chars:
                break
            
            context_parts.append(doc_text)
            current_length += len(doc_text)
        
        return "\n".join(context_parts)
