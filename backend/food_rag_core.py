"""
Hệ thống RAG core cho gợi ý món ăn theo nguyên liệu
Xử lý câu hỏi tự nhiên và tìm kiếm thông minh
"""

import pandas as pd
import numpy as np
import re
import pickle
from typing import List, Dict, Tuple, Optional
from sentence_transformers import SentenceTransformer
import faiss
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import spacy
import warnings
warnings.filterwarnings('ignore')

class FoodRAGCore:
    """
    Hệ thống RAG cho gợi ý món ăn theo nguyên liệu
    Hỗ trợ xử lý câu hỏi tự nhiên và tìm kiếm thông minh
    """
    
    def __init__(self, csv_path: str, model_name: str = 'all-MiniLM-L6-v2'):
        """
        Khởi tạo hệ thống RAG
        
        Args:
            csv_path: Đường dẫn đến file CSV dữ liệu công thức
            model_name: Tên model embedding (mặc định: all-MiniLM-L6-v2)
        """
        self.csv_path = csv_path
        self.model_name = model_name
        self.model = None
        self.df = None
        self.recipe_index = None
        self.tfidf_vectorizer = None
        self.tfidf_matrix = None
        self.processed_ingredients = []
        self.processed_recipes = []
        
        # Tải model NLP
        try:
            self.nlp = spacy.load("en_core_web_sm")
        except OSError:
            print("Warning: spaCy model not found. Using basic text processing.")
            self.nlp = None
            
        # Từ điển đồng nghĩa nguyên liệu
        self.ingredient_synonyms = {
            'chicken': ['gà', 'chicken breast', 'thigh', 'wing'],
            'beef': ['bò', 'steak', 'ground beef'],
            'pork': ['heo', 'pork belly', 'bacon'],
            'fish': ['cá', 'salmon', 'tuna', 'cod'],
            'egg': ['trứng', 'eggs'],
            'onion': ['hành', 'shallot', 'red onion'],
            'garlic': ['tỏi', 'garlic cloves'],
            'potato': ['khoai tây', 'potatoes'],
            'tomato': ['cà chua', 'tomatoes'],
            'rice': ['cơm', 'gạo'],
            'noodle': ['mì', 'pasta', 'spaghetti'],
        }
        
    def load_data(self):
        """Tải và xử lý dữ liệu công thức"""
        print("Đang tải dữ liệu...")
        self.df = pd.read_csv(self.csv_path)
        
        # Xử lý các giá trị thiếu
        self.df['Cleaned_Ingredients'] = self.df['Cleaned_Ingredients'].fillna('')
        self.df['Instructions'] = self.df['Instructions'].fillna('')
        self.df['Title'] = self.df['Title'].fillna('')
        
        print(f"Đã tải {len(self.df)} công thức")
        
    def preprocess_text(self, text: str) -> str:
        """Tiền xử lý văn bản"""
        if pd.isna(text) or text == '':
            return ""
            
        text = text.lower()
        text = re.sub(r'[^\w\s-]', ' ', text)
        text = re.sub(r'\s+', ' ', text)
        
        return text.strip()
    
    def extract_ingredients_from_text(self, text: str) -> List[str]:
        """
        Trích xuất nguyên liệu từ văn bản tự nhiên
        
        Args:
            text: Câu hỏi hoặc mô tả nguyên liệu từ người dùng
            
        Returns:
            Danh sách nguyên liệu đã làm sạch
        """
        text = self.preprocess_text(text)
        ingredients = []
        
        if self.nlp:
            doc = self.nlp(text)
            # Trích xuất nouns và compounds
            for token in doc:
                if token.pos_ in ['NOUN', 'PROPN'] and len(token.text) > 2:
                    ingredients.append(token.text)
                    
            # Trích xuất noun chunks
            for chunk in doc.noun_chunks:
                if len(chunk.text) > 2:
                    ingredients.append(chunk.text)
        else:
            # Phương pháp đơn giản
            words = text.split()
            cooking_words = {'have', 'want', 'make', 'cook', 'need', 'like', 'with', 'and', 'or', 'but', 'in', 'at', 'on', 'for'}
            ingredients = [word for word in words if word not in cooking_words and len(word) > 2]
        
        # Mở rộng với từ đồng nghĩa
        expanded_ingredients = []
        for ing in ingredients:
            expanded_ingredients.append(ing)
            for key, synonyms in self.ingredient_synonyms.items():
                if ing in synonyms or key in ing:
                    expanded_ingredients.append(key)
                    expanded_ingredients.extend(synonyms)
        
        # Loại bỏ trùng lặp và làm sạch
        unique_ingredients = list(set(expanded_ingredients))
        cleaned_ingredients = [self.preprocess_text(ing) for ing in unique_ingredients if len(ing.strip()) > 2]
        
        return cleaned_ingredients
    
    def build_embeddings(self):
        """Xây dựng embeddings cho nguyên liệu và công thức"""
        print("Đang xây dựng embeddings...")
        
        if self.model is None:
            self.model = SentenceTransformer(self.model_name)
        
        # Xử lý nguyên liệu cho mỗi công thức
        self.processed_ingredients = []
        for ingredients in self.df['Cleaned_Ingredients']:
            ingredient_list = [ing.strip().lower() for ing in ingredients.split(',')]
            ingredient_list = [self.preprocess_text(ing) for ing in ingredient_list if len(ing) > 2]
            self.processed_ingredients.append(ingredient_list)
        
        # Tạo text đại diện cho mỗi công thức
        recipe_texts = []
        for idx, row in self.df.iterrows():
            ingredients_text = ' '.join(self.processed_ingredients[idx])
            title_text = self.preprocess_text(row['Title'])
            combined_text = f"{title_text} {ingredients_text}"
            recipe_texts.append(combined_text)
        
        self.processed_recipes = recipe_texts
        
        # Xây dựng embeddings
        print("Đang tạo embeddings cho công thức...")
        recipe_embeddings = self.model.encode(recipe_texts, show_progress_bar=True)
        
        # Chuẩn hóa embeddings
        faiss.normalize_L2(recipe_embeddings)
        
        # Tạo FAISS index
        dimension = recipe_embeddings.shape[1]
        self.recipe_index = faiss.IndexFlatIP(dimension)
        self.recipe_index.add(recipe_embeddings.astype('float32'))
        
        # Xây dựng TF-IDF
        print("Đang xây dựng TF-IDF vectorizer...")
        self.tfidf_vectorizer = TfidfVectorizer(
            max_features=5000,
            stop_words='english',
            ngram_range=(1, 2)
        )
        self.tfidf_matrix = self.tfidf_vectorizer.fit_transform(recipe_texts)
        
        print("Hoàn thành xây dựng embeddings!")
    
    def search_recipes_natural_query(self, 
                                   query: str, 
                                   top_k: int = 5,
                                   similarity_threshold: float = 0.3) -> List[Dict]:
        """
        Tìm kiếm công thức dựa trên câu hỏi tự nhiên
        
        Args:
            query: Câu hỏi tự nhiên từ người dùng
            top_k: Số kết quả trả về
            similarity_threshold: Ngưỡng tương đồng
            
        Returns:
            Danh sách các công thức phù hợp
        """
        if self.recipe_index is None:
            raise ValueError("Index chưa được xây dựng. Hãy chạy build_embeddings() trước.")
        
        # Trích xuất nguyên liệu từ câu hỏi
        extracted_ingredients = self.extract_ingredients_from_text(query)
        
        if not extracted_ingredients:
            return []
        
        # Tạo query text
        query_text = ' '.join(extracted_ingredients)
        
        # Tạo embedding cho query
        query_embedding = self.model.encode([query_text])
        faiss.normalize_L2(query_embedding)
        
        # Tìm kiếm bằng FAISS
        scores, indices = self.recipe_index.search(query_embedding.astype('float32'), top_k * 2)
        
        # Tìm kiếm bổ sung bằng TF-IDF
        query_tfidf = self.tfidf_vectorizer.transform([query_text])
        tfidf_scores = cosine_similarity(query_tfidf, self.tfidf_matrix).flatten()
        
        # Kết hợp kết quả
        results = []
        seen_indices = set()
        
        for score, idx in zip(scores[0], indices[0]):
            if score < similarity_threshold or idx in seen_indices:
                continue
                
            seen_indices.add(idx)
            
            # Tính độ khớp nguyên liệu
            recipe_ingredients = self.processed_ingredients[idx]
            ingredient_match = self._calculate_ingredient_match(extracted_ingredients, recipe_ingredients)
            
            # Kết hợp điểm số
            combined_score = (score * 0.6) + (tfidf_scores[idx] * 0.2) + (ingredient_match * 0.2)
            
            # Lấy nguyên liệu khớp
            matched_ingredients = self._get_matched_ingredients(extracted_ingredients, recipe_ingredients)
            
            results.append({
                'index': idx,
                'title': self.df.iloc[idx]['Title'],
                'ingredients': self.df.iloc[idx]['Cleaned_Ingredients'],
                'instructions': self.df.iloc[idx]['Instructions'],
                'image_name': self.df.iloc[idx]['Image_Name'],
                'similarity_score': float(score),
                'tfidf_score': float(tfidf_scores[idx]),
                'ingredient_match_score': ingredient_match,
                'combined_score': combined_score,
                'extracted_ingredients': extracted_ingredients,
                'matched_ingredients': matched_ingredients,
                'missing_ingredients': [ing for ing in extracted_ingredients[:5] if ing not in matched_ingredients]
            })
        
        # Sắp xếp theo điểm kết hợp
        results.sort(key=lambda x: x['combined_score'], reverse=True)
        
        return results[:top_k]
    
    def _calculate_ingredient_match(self, query_ingredients: List[str], recipe_ingredients: List[str]) -> float:
        """Tính độ khớp nguyên liệu"""
        if not query_ingredients or not recipe_ingredients:
            return 0.0
        
        matches = 0
        for query_ing in query_ingredients:
            for recipe_ing in recipe_ingredients:
                if (query_ing in recipe_ing or 
                    recipe_ing in query_ing or
                    any(word in recipe_ing for word in query_ing.split() if len(word) > 2)):
                    matches += 1
                    break
        
        return matches / len(query_ingredients)
    
    def _get_matched_ingredients(self, query_ingredients: List[str], recipe_ingredients: List[str]) -> List[str]:
        """Lấy danh sách nguyên liệu khớp"""
        matched = []
        for query_ing in query_ingredients:
            for recipe_ing in recipe_ingredients:
                if (query_ing in recipe_ing or 
                    recipe_ing in query_ing or
                    any(word in recipe_ing for word in query_ing.split() if len(word) > 2)):
                    matched.append(recipe_ing)
                    break
        return matched
    
    def get_recipe_suggestions_natural(self, 
                                     query: str, 
                                     top_k: int = 5) -> str:
        """
        Tạo gợi ý món ăn dựa trên câu hỏi tự nhiên
        
        Args:
            query: Câu hỏi tự nhiên từ người dùng
            top_k: Số lượng món ăn gợi ý
            
        Returns:
            Chuỗi text chứa gợi ý món ăn
        """
        results = self.search_recipes_natural_query(query, top_k)
        
        if not results:
            return f"❌ Không tìm thấy món ăn phù hợp với yêu cầu: \"{query}\""
        
        # Tạo response
        response = f"🍳 **Gợi ý món ăn cho: \"{query}\"**\n\n"
        response += f"🔍 Đã trích xuất nguyên liệu: {', '.join(results[0]['extracted_ingredients'])}\n\n"
        
        for i, recipe in enumerate(results, 1):
            response += f"**{i}. {recipe['title']}**\n"
            response += f"   📊 Độ phù hợp: {recipe['combined_score']:.2f}\n"
            response += f"   🥘 Nguyên liệu khớp: {', '.join(recipe['matched_ingredients'][:3])}\n"
            
            if recipe['missing_ingredients']:
                response += f"   ⚠️ Thiếu: {', '.join(recipe['missing_ingredients'])}\n"
            
            # Hiển thị một phần hướng dẫn
            instructions = recipe['instructions'][:200] + "..." if len(recipe['instructions']) > 200 else recipe['instructions']
            response += f"   📝 Hướng dẫn: {instructions}\n\n"
        
        return response
    
    def save_index(self, save_dir: str = "embeddings"):
        """Lưu index và các thành phần đã xử lý"""
        import os
        os.makedirs(save_dir, exist_ok=True)
        
        # Lưu FAISS index
        faiss.write_index(self.recipe_index, f"{save_dir}/recipe_index.faiss")
        
        # Lưu các thành phần khác
        with open(f"{save_dir}/processed_data.pkl", 'wb') as f:
            pickle.dump({
                'processed_ingredients': self.processed_ingredients,
                'processed_recipes': self.processed_recipes,
                'tfidf_vectorizer': self.tfidf_vectorizer,
                'tfidf_matrix': self.tfidf_matrix,
                'df': self.df
            }, f)
        
        print(f"Đã lưu index vào thư mục {save_dir}")
    
    def load_index(self, save_dir: str = "embeddings"):
        """Tải index và các thành phần đã xử lý"""
        import os
        
        # Tải FAISS index
        self.recipe_index = faiss.read_index(f"{save_dir}/recipe_index.faiss")
        
        # Tải các thành phần khác
        with open(f"{save_dir}/processed_data.pkl", 'rb') as f:
            data = pickle.load(f)
            self.processed_ingredients = data['processed_ingredients']
            self.processed_recipes = data['processed_recipes']
            self.tfidf_vectorizer = data['tfidf_vectorizer']
            self.tfidf_matrix = data['tfidf_matrix']
            self.df = data['df']
        
        print(f"Đã tải index từ thư mục {save_dir}")
        
        # Khởi tạo model nếu chưa có
        if self.model is None:
            print(f"Đang tải model {self.model_name}...")
            self.model = SentenceTransformer(self.model_name)

if __name__ == "__main__":
    # Khởi tạo hệ thống
    rag_system = FoodRAGCore("cleaned_food_recipes.csv")
    
    # Tải dữ liệu
    rag_system.load_data()
    
    # Xây dựng embeddings
    print("Đang xây dựng index...")
    rag_system.build_embeddings()
    
    # Lưu index
    rag_system.save_index()
    
    # Test với các câu hỏi tự nhiên
    test_queries = [
        "I have chicken, garlic, and onion, what can I make?",
        "What can I cook with potatoes and eggs?",
        "I want to make something with beef and rice",
        "Have fish and tomatoes, any suggestions?",
        "Got pasta and cheese, what recipe?"
    ]
    
    for query in test_queries:
        print("\n" + "="*60)
        suggestions = rag_system.get_recipe_suggestions_natural(query, top_k=3)
        print(suggestions)
