import json
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


class FAQMatcher:

    def __init__(self, data_path):
        with open(data_path, 'r', encoding='utf-8') as f:
            data = json.load(f)

        self.faqs = data["faqs"]

        # Combine question + variations
        self.questions = []
        self.faq_map = []

        for faq in self.faqs:
            self.questions.append(faq["question"])
            self.faq_map.append(faq)

            for v in faq.get("variations", []):
                self.questions.append(v)
                self.faq_map.append(faq)

        # FAST vectorizer
        self.vectorizer = TfidfVectorizer(
            stop_words='english',
            max_features=2000
        )

        self.vectors = self.vectorizer.fit_transform(self.questions)

    def find_best_match(self, user_query):
        query_vec = self.vectorizer.transform([user_query])

        similarity = cosine_similarity(query_vec, self.vectors)
        best_idx = similarity.argmax()
        score = similarity[0][best_idx] * 100

        if score > 40:  # threshold
            return {
                "status": "success",
                "matched_faq": self.faq_map[best_idx],
                "confidence": score
            }

        return {
            "status": "fail",
            "confidence": score
        }