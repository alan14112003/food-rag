import google.generativeai as genai
import os
import time
import json
import re
from typing import Dict, Any, List
from .config import Config
from .utils import TextProcessor

class GeminiGenerator:
    def __init__(self):
        self.api_key = Config.GOOGLE_API_KEY
        self.model_name = Config.LLM_MODEL_NAME
        self.model = None
        self.max_retries = 3
        self.base_delay = 5  # Base delay in seconds for retry
        self._setup()
        
    def _setup(self):
        """Configure Gemini API."""
        if not self.api_key:
            print("⚠️ Warning: GOOGLE_API_KEY not found in environment variables.")
            return
            
        genai.configure(api_key=self.api_key)
        self.model = genai.GenerativeModel(self.model_name)

    def translate_and_extract_query(self, query: str) -> Dict[str, Any]:
        """
        Detects query language, translates non-English (e.g. Vietnamese) queries into English
        search terms, and extracts key ingredients.
        """
        # Fast local heuristic check first
        is_vi = TextProcessor.is_vietnamese(query)
        local_en_query, local_ingredients = TextProcessor.extract_vietnamese_query_local(query) if is_vi else (query, TextProcessor.extract_ingredients(query))

        if not self.model:
            return {
                "detected_language": "vi" if is_vi else "en",
                "english_query": local_en_query,
                "ingredients": local_ingredients
            }

        # Prompt Gemini for accurate query translation & ingredient extraction
        prompt = f"""You are a culinary search assistant.
Analyze this user recipe search query: "{query}"

Tasks:
1. Detect language ("vi" for Vietnamese, "en" for English, or other).
2. If non-English (e.g. Vietnamese), translate the search intent into concise English search keywords for recipe retrieval. If English, keep or refine keywords.
3. Extract all cooking ingredients mentioned or implied as lowercase singular English words (e.g. ["chicken", "tomato", "mushroom"]).

Respond ONLY with a valid JSON object in this exact format:
{{"detected_language": "vi", "english_query": "chicken and tomato", "ingredients": ["chicken", "tomato"]}}
"""
        for attempt in range(self.max_retries):
            try:
                response = self.model.generate_content(prompt)
                text = response.text.strip()
                # Clean up markdown code block if present
                if text.startswith("```"):
                    text = re.sub(r"^```[a-zA-Z]*\n", "", text)
                    text = re.sub(r"\n```$", "", text).strip()
                data = json.loads(text)
                
                # Merge with local ingredients if any were found
                if local_ingredients:
                    for ing in local_ingredients:
                        if ing not in data.get("ingredients", []):
                            data.setdefault("ingredients", []).append(ing)

                return {
                    "detected_language": data.get("detected_language", "vi" if is_vi else "en"),
                    "english_query": data.get("english_query", local_en_query),
                    "ingredients": data.get("ingredients", local_ingredients)
                }
            except Exception as e:
                if attempt < self.max_retries - 1:
                    time.sleep(1)
                    continue
                break

        # Fallback to local rule-based extraction
        return {
            "detected_language": "vi" if is_vi else "en",
            "english_query": local_en_query,
            "ingredients": local_ingredients
        }
        
    def generate(self, query: str, context: str, language: str = "en") -> str:
        """Generate a response based on query, context and target language."""
        if not self.model:
            return "⚠️ LLM not initialized. Please check your GOOGLE_API_KEY."

        if language == "vi":
            prompt = f"""Bạn là một chuyên gia ẩm thực và trợ lý nấu ăn thông minh, thân thiện. Sử dụng danh sách các công thức nấu ăn được cung cấp dưới đây để trả lời câu hỏi của người dùng HOÀN TOÀN BẰNG TIẾNG VIỆT.

Câu hỏi của người dùng: {query}

Dữ liệu công thức tìm được (Context):
{context}

Hướng dẫn trả lời:
1. Gợi ý 1 đến 3 món ăn phù hợp nhất từ dữ liệu được cung cấp dựa trên nguyên liệu hoặc yêu cầu của người dùng.
2. BẮT BUỘC: Khi nhắc đến tên một món ăn, LUÔN LUÔN kèm theo mã định danh của nó theo đúng cú pháp chính xác: [ID: <id>].
   Ví dụ: "Gà nướng sốt cà chua [ID: 6925aa1c47088b02af8cb487]". Bạn hãy dịch tên món sang tiếng Việt tự nhiên và có thể mở ngoặc tên tiếng Anh gốc.
3. Giải thích ngắn gọn lý do tại sao món ăn này phù hợp với nguyên liệu người dùng đang có.
4. Tóm tắt các nguyên liệu chính và hướng dẫn các bước nấu cơ bản bằng tiếng Việt để người dùng có thể thực hiện dễ dàng.
5. Nếu không có món ăn nào phù hợp với nguyên liệu, hãy lịch sự thông báo và gợi ý cách phối hợp nguyên liệu khác.
6. Giữ câu trả lời súc tích, văn phong tự nhiên, ấm áp và truyền cảm hứng nấu nướng.
"""
        else:
            prompt = f"""You are a helpful cooking assistant. Use the provided recipes to answer the user's request.
        
User Query: {query}

Context (Retrieved Recipes):
{context}

Instructions:
1. Suggest the best matching recipe(s) from the context.
2. Briefly explain why it fits the user's ingredients.
3. If multiple recipes match, list them in order of relevance.
4. IMPORTANT: When mentioning a recipe, ALWAYS include its ID in this format: [ID: <id>]. Example: "Spaghetti Carbonara [ID: 123]".
5. If no good match is found, politely say so.
6. Keep the response concise and friendly.
"""
        
        for attempt in range(self.max_retries):
            try:
                response = self.model.generate_content(prompt)
                return response.text
            except Exception as e:
                error_str = str(e)
                
                # Check if it's a rate limit error (429)
                if "429" in error_str or "quota" in error_str.lower() or "rate" in error_str.lower():
                    if attempt < self.max_retries - 1:
                        delay = self.base_delay * (2 ** attempt)
                        print(f"⏳ Rate limit hit. Waiting {delay} seconds before retry {attempt + 2}/{self.max_retries}...")
                        time.sleep(delay)
                        continue
                    else:
                        return "⚠️ Hệ thống đang bận do giới hạn lưu lượng AI. Vui lòng thử lại sau giây lát."
                
                return f"❌ Lỗi xử lý từ AI: {error_str}"
        
        return "❌ Không thể tạo phản hồi sau nhiều lần thử lại."
