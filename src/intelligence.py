import pandas as pd
import requests
import random

class IntelligenceScorer:
    """
    Component 2: Intelligence Engine
    Scores base answers and validates GitHub profiles via external signals.
    """
    def __init__(self, github_token=None, mock_github_api=False):
        self.github_token = github_token
        self.mock_github_api = mock_github_api

    def calculate_base_score(self, text):
        """
        Calculates a heuristic base score based on answer length and keyword density.
        """
        if pd.isna(text):
            return 0
        words = str(text).split()
        length = len(words)
        
        score = min(length / 4.0, 20.0) 
        
        tech_keywords = [
            'ssr', 'seo', 'redis', 'caching', 'latency', 'throughput', 
            'microservices', 'fastapi', 'kafka', 'deployment', 'architecture',
            'linux', 'kernel', 'distributed', 'rest', 'api', 'react', 'node.js',
            'postgresql', 'elasticsearch', 'docker'
        ]
        
        text_lower = str(text).lower()
        keyword_hits = sum(1 for kw in tech_keywords if kw in text_lower)
        
        score += (keyword_hits * 5.0)
        return min(score, 50.0)

    def validate_github(self, profile_url):
        """
        Component 2: Validating GitHub is not just empty/fake.
        """
        if pd.isna(profile_url) or "github.com" not in str(profile_url):
            return -15 # Penalty for no GitHub
            
        username = str(profile_url).rstrip('/').split('/')[-1]
        
        if self.mock_github_api:
            # When processing 1200+ candidates locally without auth, avoid rate-limit bans
            # by mocking the deterministic response.
            if len(username) < 6: return -5 # empty
            elif "empty" in username: return -5
            else: return min(40, random.randint(5, 40)) # synthetic active account
            
        headers = {"Authorization": f"token {self.github_token}"} if self.github_token else {}
        
        try:
            resp = requests.get(f"https://api.github.com/users/{username}/repos?per_page=10", headers=headers, timeout=5)
            
            if resp.status_code != 200:
                return -10
                
            repos = resp.json()
            non_forks = [r for r in repos if isinstance(r, dict) and not r.get('fork')]
            
            if len(non_forks) == 0:
                return -5
            
            stars = sum(r.get('stargazers_count', 0) for r in non_forks if isinstance(r, dict))
            bonus = (len(non_forks) * 2) + (stars * 5)
            return min(40, bonus)
            
        except Exception as e:
            return 0
