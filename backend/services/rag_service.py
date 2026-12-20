from core.retriever import RecipeRetriever
from core.llm import GeminiGenerator
from typing import List, Dict, Any

class RAGService:
    _instance = None
    
    def __init__(self):
        print("🍳 Initializing RAG Service Components...")
        self.retriever = RecipeRetriever()
        # Initialize retriever (loads data and index)
        self.retriever.initialize()
        self.llm = GeminiGenerator()
    
    @classmethod
    def get_instance(cls):
        if cls._instance is None:
            cls._instance = cls()
        return cls._instance
    
    def get_recipe_suggestions_natural(self, query: str, top_k: int = 5) -> Dict[str, Any]:
        """
        Get natural language recipe suggestions based on query with Cross-Lingual support.
        Automatically detects language (e.g. Vietnamese), translates search terms to English,
        retrieves matching recipes, and generates natural responses in the user's language.
        """
        # 1. Translate & extract query for cross-lingual retrieval
        print(f"🔍 Original query: {query}")
        parsed_query = self.llm.translate_and_extract_query(query)
        detected_language = parsed_query.get("detected_language", "en")
        english_query = parsed_query.get("english_query", query)
        ingredients = parsed_query.get("ingredients", [])

        print(f"🌐 Detected language: {detected_language}")
        print(f"🔄 Search keywords (English): {english_query}")
        print(f"🥦 Extracted ingredients: {ingredients}")

        # 2. Retrieve relevant recipes using English keywords & ingredients
        results = self.retriever.search(
            query=english_query,
            ingredients=ingredients if ingredients else None,
            top_k=top_k
        )
        
        if not results:
            fallback_msg = (
                "Rất tiếc, tôi không tìm thấy công thức nào phù hợp với các nguyên liệu bạn yêu cầu. Bạn hãy thử gợi ý thêm nguyên liệu khác nhé!"
                if detected_language == "vi"
                else "I couldn't find any recipes matching your request. Try listing some other ingredients!"
            )
            return {
                "llm_response": fallback_msg,
                "recipes": []
            }

        # 3. Format context for LLM and collect recipes
        context_parts = []
        recipes_list = []
        
        for i, item in enumerate(results, 1):
            recipe = item['recipe']
            part = f"Recipe {i}: {recipe['title']} [ID: {recipe['id']}]\n"
            part += f"Ingredients: {recipe['ingredients']}\n"
            instructions = recipe['instructions']
            if len(instructions) > 500:
                instructions = instructions[:500] + "..."
            part += f"Instructions: {instructions}\n"
            context_parts.append(part)
            
            recipes_list.append({
                "id": recipe['id'],
                "title": recipe['title'],
                "ingredients": recipe['ingredients'],
                "instructions": recipe['instructions'],
                "image_name": recipe.get('image_name', '')
            })
            
        context = "\n---\n".join(context_parts)
        
        # 4. Generate response using LLM in the user's language
        print(f"🤖 Generating response with LLM in [{detected_language}]...")
        llm_response = self.llm.generate(
            query=query,
            context=context,
            language=detected_language
        )
        
        return {
            "llm_response": llm_response,
            "recipes": recipes_list
        }
