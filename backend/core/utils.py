import re
from typing import List, Set, Tuple

class TextProcessor:
    VIETNAMESE_CHARS = set("àáạảãâầấậẩẫăằắặẳẵèéẹẻẽêềếệểễìíịỉĩòóọỏõôồốộổỗơờớợởỡùúụủũưừứựửữỳýỵỷỹđÀÁẠẢÃÂẦẤẬẨẪĂẰẮẶẲẴÈÉẸẺẼÊỀẾỆỂỄÌÍỊỈĨÒÓỌỎÕÔỒỐỘỔỖƠỜỚỢỞỠÙÚỤỦŨƯỪỨỰỬỮỲÝỴỶỸĐ")

    # Common Vietnamese food/ingredient to English mapping for fast local fallback
    VIETNAMESE_INGREDIENTS_MAP = {
        "thịt gà": "chicken",
        "thịt ức gà": "chicken breast",
        "ức gà": "chicken breast",
        "cánh gà": "chicken wings",
        "đùi gà": "chicken drumsticks",
        "gà": "chicken",
        "thịt bò": "beef",
        "thịt thăn bò": "beef sirloin",
        "bắp bò": "beef shank",
        "bò": "beef",
        "thịt heo": "pork",
        "thịt lợn": "pork",
        "thịt ba chỉ": "pork belly",
        "ba rọi": "pork belly",
        "sườn heo": "pork ribs",
        "sườn": "ribs",
        "tôm": "shrimp",
        "tép": "shrimp",
        "cá": "fish",
        "cá hồi": "salmon",
        "cá ngừ": "tuna",
        "cá thu": "mackerel",
        "mực": "squid",
        "bạch tuộc": "octopus",
        "trứng gà": "egg",
        "trứng vịt": "egg",
        "trứng": "egg",
        "cà chua bi": "cherry tomatoes",
        "cà chua": "tomato",
        "khoai tây": "potato",
        "khoai lang": "sweet potato",
        "cà rốt": "carrot",
        "hành tây": "onion",
        "hành lá": "scallion",
        "hành tím": "shallot",
        "tỏi": "garlic",
        "ớt chuông": "bell pepper",
        "ớt": "chili",
        "gừng": "ginger",
        "sả": "lemongrass",
        "nấm hương": "shiitake mushroom",
        "nấm rơm": "straw mushroom",
        "nấm kim châm": "enoki mushroom",
        "nấm": "mushroom",
        "sữa tươi": "milk",
        "sữa": "milk",
        "bơ": "butter",
        "phô mai": "cheese",
        "gạo": "rice",
        "cơm": "rice",
        "mì": "noodle",
        "bún": "rice noodles",
        "bắp cải": "cabbage",
        "rau cải": "cabbage",
        "súp lơ": "broccoli",
        "bông cải": "broccoli",
        "cần tây": "celery",
        "đậu phụ": "tofu",
        "đậu hũ": "tofu",
        "đậu cô ve": "green beans",
        "đậu hà lan": "peas",
        "ngô": "corn",
        "bắp": "corn",
        "dưa chuột": "cucumber",
        "dưa leo": "cucumber",
        "chanh": "lemon",
        "chanh xanh": "lime",
        "nước cốt dừa": "coconut milk",
        "mật ong": "honey",
        "tiêu": "pepper",
        "dầu ô liu": "olive oil",
        "nước tương": "soy sauce",
        "xì dầu": "soy sauce",
        "nước mắm": "fish sauce"
    }

    VI_STOPWORDS = {
        'tôi', 'mình', 'có', 'muốn', 'nấu', 'món', 'gì', 'với', 'và', 'cho', 
        'hãy', 'gợi', 'ý', 'tìm', 'kiếm', 'làm', 'được', 'ngon', 'những', 'các', 
        'nào', 'trong', 'tủ', 'lạnh', 'bếp', 'bữa', 'tối', 'trưa', 'sáng', 'cách', 
        'cần', 'thể', 'hỏi', 'chỉ', 'giúp', 'nhé', 'ạ'
    }

    @staticmethod
    def is_vietnamese(text: str) -> bool:
        """Detect if text is likely Vietnamese."""
        if not text:
            return False
        # Check diacritics
        if any(ch in TextProcessor.VIETNAMESE_CHARS for ch in text):
            return True
        # Check Vietnamese common stopwords
        words = text.lower().split()
        vi_word_count = sum(1 for w in words if w in TextProcessor.VI_STOPWORDS)
        return vi_word_count >= 2

    @staticmethod
    def extract_vietnamese_query_local(query: str) -> Tuple[str, List[str]]:
        """
        Local heuristic to extract English ingredients and search query from Vietnamese.
        Used as instant offline fallback.
        """
        lower_query = query.lower()
        extracted_ingredients = []
        translated_keywords = []

        # Check matched ingredient phrases from longest to shortest
        sorted_patterns = sorted(TextProcessor.VIETNAMESE_INGREDIENTS_MAP.keys(), key=lambda x: len(x), reverse=True)
        temp_text = lower_query
        for pattern in sorted_patterns:
            if pattern in temp_text:
                en_ing = TextProcessor.VIETNAMESE_INGREDIENTS_MAP[pattern]
                if en_ing not in extracted_ingredients:
                    extracted_ingredients.append(en_ing)
                    translated_keywords.append(en_ing)
                temp_text = temp_text.replace(pattern, " ")

        if translated_keywords:
            english_query = " ".join(translated_keywords)
        else:
            english_query = query

        return english_query, extracted_ingredients

    @staticmethod
    def preprocess(text: str) -> str:
        """Clean and normalize text."""
        if not text:
            return ""
        text = text.lower()
        text = re.sub(r'[^\w\s-]', ' ', text)
        text = re.sub(r'\s+', ' ', text)
        return text.strip()

    @staticmethod
    def extract_ingredients(query: str) -> List[str]:
        """
        Extract potential ingredients from query (English only).
        """
        # Common English keywords to remove
        stopwords = {
            'i', 'have', 'want', 'to', 'make', 'cook', 'with', 'and', 'what', 
            'can', 'recipe', 'suggestions', 'for', 'from', 'these', 'ingredients',
            'got', 'need', 'some', 'any', 'dishes', 'meals', 'is', 'are', 'a', 'an',
            'the', 'please', 'give', 'me', 'show', 'find', 'search', 'looking'
        }
        
        text = TextProcessor.preprocess(query)
        words = text.split()
        
        ingredients = []
        current_ingredient = []
        
        for word in words:
            if word in stopwords:
                if current_ingredient:
                    ingredients.append(' '.join(current_ingredient))
                    current_ingredient = []
            else:
                current_ingredient.append(word)
                
        if current_ingredient:
            ingredients.append(' '.join(current_ingredient))
            
        # Filter short words and duplicates
        unique_ingredients = []
        seen = set()
        for ing in ingredients:
            clean_ing = ing.rstrip('s') if ing.endswith('s') and len(ing) > 3 else ing
            
            if len(ing) > 1 and clean_ing not in seen:
                unique_ingredients.append(ing)
                seen.add(clean_ing)
                
        return unique_ingredients

    @staticmethod
    def format_for_llm(recipes: List[dict]) -> str:
        """Format retrieved recipes as context for LLM."""
        context = "Here are the relevant recipes found based on the user's ingredients:\n\n"
        for i, item in enumerate(recipes, 1):
            recipe = item['recipe']
            context += f"Recipe {i} [ID: {recipe['id']}]: {recipe['title']}\n"
            context += f"Ingredients: {recipe['ingredients']}\n"
            context += f"Instructions: {recipe['instructions'][:500]}...\n"
            context += "\n"
        return context
