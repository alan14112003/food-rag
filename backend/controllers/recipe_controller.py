from services.rag_service import RAGService
from core.db import db
from dtos.recipe import RecipeResponse
from dtos.search_dto import SearchResponse
from typing import List, Optional, Dict, Any
from bson import ObjectId

class RecipeController:
    @staticmethod
    def search_recipes(query: str, top_k: int = 10) -> Dict[str, Any]:
        rag = RAGService.get_instance()
        return rag.get_recipe_suggestions_natural(query, top_k=top_k)

    @staticmethod
    def get_recipe_details(recipe_id: str) -> Optional[RecipeResponse]:
        collection = db.get_collection("recipes")
        try:
            try:
                query = {"_id": ObjectId(recipe_id)}
            except Exception:
                query = {"_id": recipe_id}
                
            doc = collection.find_one(query)
            
            if doc:
                return RecipeResponse(
                    id=str(doc["_id"]),
                    title=doc.get("Title", ""),
                    ingredients=doc.get("Cleaned_Ingredients", ""),
                    instructions=doc.get("Instructions", ""),
                    image_name=doc.get("Image_Name", "")
                )
        except Exception as e:
            print(f"Error fetching recipe details: {e}")
            pass
        return None

    @staticmethod
    def get_random_recipes(limit: int = 10) -> List[RecipeResponse]:
        collection = db.get_collection("recipes")
        pipeline = [{"$sample": {"size": limit}}]
        cursor = collection.aggregate(pipeline)
        
        recipes = []
        for doc in cursor:
            recipes.append(RecipeResponse(
                id=str(doc["_id"]),
                title=doc.get("Title", ""),
                ingredients=doc.get("Cleaned_Ingredients", ""),
                instructions=doc.get("Instructions", ""),
                image_name=doc.get("Image_Name", "")
            ))
        return recipes

    @staticmethod
    def generate_ai_guide(recipe_id: str, language: str = "vi", force_refresh: bool = False) -> Optional[Dict[str, Any]]:
        collection = db.get_collection("recipes")
        try:
            query = {"_id": ObjectId(recipe_id)}
        except Exception:
            query = {"_id": recipe_id}
            
        doc = collection.find_one(query)
        if not doc:
            return None
            
        title = doc.get("Title", "")
        cache_key = f"ai_guide_{language}"
        
        # Return cached guide if available and not force refreshing
        if not force_refresh and doc.get(cache_key):
            return {
                "recipe_id": str(doc["_id"]),
                "title": title,
                "guide": doc[cache_key],
                "language": language,
                "cached": True
            }
            
        ingredients = doc.get("Cleaned_Ingredients", "")
        instructions = doc.get("Instructions", "")
        
        rag = RAGService.get_instance()
        if not rag.llm.model:
            return {
                "recipe_id": str(doc["_id"]),
                "title": title,
                "guide": "⚠️ AI service is currently unavailable. Please verify your GOOGLE_API_KEY.",
                "language": language,
                "cached": False
            }
            
        if language == "vi":
            prompt = f"""Bạn là một Bếp trưởng chuyên nghiệp và Chuyên gia ẩm thực đầy nhiệt huyết.
Hãy phân tích công thức nấu ăn sau đây và viết một bài viết hướng dẫn nấu ăn chi tiết, bài bản từ A đến Z HOÀN TOÀN BẰNG TIẾNG VIỆT, tựa như một bài viết chuyên sâu trên blog ẩm thực hàng đầu:

Tên món gốc: {title}
Danh sách nguyên liệu gốc:
{ingredients}

Hướng dẫn nấu gốc:
{instructions}

---
Hãy cấu trúc bài viết hướng dẫn theo định dạng Markdown sinh động, rõ ràng như sau:

## 🍽️ [Tên món ăn dịch sang tiếng Việt hấp dẫn] ({title})

### 📖 Giới thiệu món ăn
- Một đoạn văn ngắn (3-4 câu) miêu tả sức hấp dẫn, hương vị chủ đạo và cảm giác khi thưởng thức món ăn này.
- **Độ khó:** Dễ / Trung bình / Khá
- **Thời gian chuẩn bị:** ~... phút | **Thời gian nấu:** ~... phút
- **Khẩu phần:** ... người ăn

### 🛒 Danh sách nguyên liệu chi tiết
(Dịch sang tiếng Việt, phân nhóm rõ ràng kèm định lượng cụ thể và gợi ý nguyên liệu thay thế nếu khó mua):
- **Nguyên liệu chính:** (thịt, cá, rau củ...)
- **Gia vị & Nước sốt:** (các loại sốt, dầu, gia vị ướp...)
- **Gợi ý thay thế:** (nếu có nguyên liệu Âu/Mỹ hiếm, hãy gợi ý cách thay thế bằng nguyên liệu phổ biến ở chợ/siêu thị Việt Nam)

### 🔪 Sơ chế & Chuẩn bị
- Hướng dẫn chi tiết cách rửa sạch, khử mùi, ướp gia vị (nêu rõ thời gian ướp để ngấm vị).
- Cách cắt thái các loại rau củ hoặc thịt đúng thớ để khi nấu đạt độ mềm ngon nhất.

### 🍳 Các bước thực hiện chi tiết
(Chia thành các bước tuần tự 1, 2, 3... rõ ràng, nêu rõ mức lửa: Lửa lớn / Vừa / Nhỏ, thời gian chính xác từng bước và dấu hiệu nhận biết thức ăn đạt chuẩn):
1. **Bước 1: ...**
2. **Bước 2: ...**
3. **Bước 3: ...**

### 💡 Bí quyết đầu bếp (Chef's Tips)
- 2 đến 3 mẹo nhỏ nhưng cực kỳ đắt giá giúp món ăn tròn vị, không bị cháy, khô hoặc nát.

### 🥗 Trình bày & Thưởng thức
- Gợi ý cách bày biện đĩa ăn cho bắt mắt, rắc thêm gia vị/rau thơm nào khi dọn ra bàn.
- Món ăn này ngon nhất khi ăn kèm với món gì (cơm nóng, bánh mì, salad, rượu vang, v.v.).

Hãy viết với văn phong truyền cảm hứng, ấm áp, tỉ mỉ và chuẩn văn hóa ẩm thực!
"""
        else:
            prompt = f"""You are a Master Chef and culinary writer.
Analyze the following recipe and write a comprehensive, inspiring step-by-step cooking guide and masterclass article:

Recipe Title: {title}
Original Ingredients:
{ingredients}

Original Instructions:
{instructions}

---
Structure the guide in clean Markdown:
## 🍽️ {title}

### 📖 Overview & Flavor Profile
- Description of flavors, texture, difficulty level, prep time, cook time, and yield.

### 🛒 Detailed Ingredients & Measurements
- Categorized (Main Proteins/Veggies, Seasonings & Sauces, Garnishes).
- Practical ingredient substitutions where applicable.

### 🔪 Prep & Mise en Place
- Cleaning, marinating, knife cuts, and prep tips.

### 🍳 Step-by-Step Cooking Guide
- Detailed chronological steps specifying heat levels, timing, visual and aroma cues.

### 💡 Chef's Secret Tips
- Critical culinary techniques to avoid common mistakes and elevate the dish.

### 🥗 Plating & Serving Suggestions
- Pairing ideas and presentation aesthetics.
"""

        guide_text = ""
        try:
            response = rag.llm.model.generate_content(prompt)
            guide_text = response.text
            # Cache into MongoDB
            collection.update_one(
                {"_id": doc["_id"]},
                {"$set": {cache_key: guide_text}}
            )
        except Exception as e:
            guide_text = f"❌ Error generating AI guide: {str(e)}"
            
        return {
            "recipe_id": str(doc["_id"]),
            "title": title,
            "guide": guide_text,
            "language": language,
            "cached": False
        }
