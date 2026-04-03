import pandas as pd
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

class AntiCheatEngine:
    """
    Component 4: Anti-Cheat System
    Detects AI-generated text via heuristics and detects cross-candidate 
    copy rings using localized embeddings.
    """
    def __init__(self):
        # Fingerprints commonly used by default ChatGPT/Claude models
        self.ai_fingerprints = [
            "delve", 
            "in today's rapidly evolving", 
            "testament to", 
            "crucial role", 
            "seamless integration",
            "landscape", 
            "comprehensive overview",
            "i'd be happy to help",
            "however, it is important to note"
        ]
        
    def score_ai_fingerprints(self, text):
        """
        Counts the number of common AI catchphrases present in the text.
        Each phrase counts as a 'strike'.
        """
        if pd.isna(text):
            return 0
        text_lower = str(text).lower()
        return sum(1 for phrase in self.ai_fingerprints if phrase in text_lower)

    def detect_copy_rings(self, df, text_column, similarity_threshold=0.60):
        """
        Calculates pairwise cosine similarity across all applicant answers.
        Flags any applicant who has >60% similarity with ANY other applicant.
        """
        texts = df[text_column].fillna("").tolist()
        
        if len(texts) < 2:
            df['In_Copy_Ring'] = False
            return df
            
        vectorizer = TfidfVectorizer(stop_words='english')
        tfidf_matrix = vectorizer.fit_transform(texts)
        
        # Calculate N x N similarity matrix
        sim_matrix = cosine_similarity(tfidf_matrix)
        
        copy_flags = []
        for i in range(len(texts)):
            sims = sim_matrix[i].copy()
            sims[i] = 0.0 # Ignore self-similarity (which is 1.0)
            
            # If maximum similarity with any peer exceeds threshold, flag them
            if np.max(sims) > similarity_threshold:
                copy_flags.append(True)
            else:
                copy_flags.append(False)
                
        df['In_Copy_Ring'] = copy_flags
        return df
