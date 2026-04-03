import pandas as pd
from src.intelligence import IntelligenceScorer
from src.anti_cheat import AntiCheatEngine

def run_scoring_pipeline(df):
    """
    Takes a DataFrame of candidates and returns the ranked DataFrame.
    """
    if df.empty:
        return df

    # High volume mock scaling to prevent GitHub API bans
    use_mock_api = len(df) > 60
    scorer = IntelligenceScorer(github_token=None, mock_github_api=use_mock_api)
    ac_engine = AntiCheatEngine()

    df['Base_Score'] = df.get('Technical_Answer', pd.Series(dtype=str)).apply(scorer.calculate_base_score)
    df['GitHub_Score'] = df.get('GitHub_Link', pd.Series(dtype=str)).apply(scorer.validate_github)

    df['AI_Strikes'] = df.get('Technical_Answer', pd.Series(dtype=str)).apply(ac_engine.score_ai_fingerprints)
    
    if len(df) > 1:
        df = ac_engine.detect_copy_rings(df, 'Technical_Answer', similarity_threshold=0.60)
    else:
        df['In_Copy_Ring'] = False

    df['Penalty'] = df['AI_Strikes'] * 20
    df.loc[df['In_Copy_Ring'] == True, 'Penalty'] += 100 
    
    df['Final_Score'] = df['Base_Score'] + df['GitHub_Score'] - df['Penalty']
    
    def assign_tier(row):
        if row['In_Copy_Ring']: return "Reject - Copy Ring"
        if row['AI_Strikes'] >= 3: return "Reject - High AI Likelihood"
        if row['Final_Score'] >= 50: return "Fast-Track"
        if row['Final_Score'] >= 25: return "Standard"
        if row['Final_Score'] < 0: return "Reject - Poor Score"
        return "Review"
        
    df['Tier'] = df.apply(assign_tier, axis=1)
    
    return df.sort_values(by='Final_Score', ascending=False)
