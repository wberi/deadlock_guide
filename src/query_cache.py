from sentence_transformers import CrossEncoder

#cache item class
class QueryItem:
    def __init__(self, question="", query="", age=0, value=0, doc=None):
        self.question = question
        self.query = query
        self.age = age
        self.value = value
        self.doc = doc

#cache class
class QueryCache:
    def __init__(self, cache_size=20, similarity_threshold=0.8):
        if cache_size < 1:
            raise ValueError("Cache size must be at least 1!")
        
        self.cache_size = cache_size
        self.similarity_threshold = similarity_threshold
        self.items = []
        self.model = CrossEncoder("cross-encoder/stsb-roberta-base") #model for semantic similarity check

    #age cache items
    def age_cache(self):
        for item in self.items:
            item.age += 1

    #add cache item without aging
    def pre_cache_item(self, item: QueryItem):
        if len(self.items) >= self.cache_size:
            self.remove_item()

        item.age = 0
        self.items.append(item)

    #add item to cache
    def add_item(self, item: QueryItem):
        normalized = item.question.strip().lower()
        if any(existing.question.strip().lower() == normalized for existing in self.items):
            return

        self.age_cache()

        if len(self.items) >= self.cache_size:
            self.remove_item()

        item.age = 0
        self.items.append(item)

    #remove item with the highest age and lowest value
    def remove_item(self):
        if self.items:
            self.items.remove(min(self.items, key=lambda x: (-x.age, x.value)))

    #clear everything from cache
    def flush_cache(self):
        self.items.clear()

    #search for an item in cache based on semantic similarity
    def get_item(self, question: str) -> QueryItem | None:
        best_item = None
        best_score = -1.0

        for item in self.items:
            score = self.model.predict((item.question, question))

            if score >= self.similarity_threshold and score > best_score:
                best_score = score
                best_item = item

        return best_item