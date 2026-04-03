import os
import pandas as pd
from src.intelligence import IntelligenceScorer
from src.anti_cheat import AntiCheatEngine
from src.engagement import EngagementEngine
from src.learning import SelfLearningKnowledgeBase

def main():
    print("="*60)
    print("🚀 INIT: FULL Autonomous Hiring System Pipeline (Components 1-6)")
    print("="*60)
    
    # --- COMPONENT 1: ACCESS ---
    from src.scraper import scrape_candidates_from_browser
    scrape_candidates_from_browser()
    
    data_path = os.path.join("data", "mock_applicants_batch_1.csv")
    if not os.path.exists(data_path):
        print(f"Error: Run generate_mock_data.py first!")
        return

    print("\n[Step 1] Loading Applicant Data...")
    df = pd.read_csv(data_path)
    print(f"Loaded {len(df)} candidates.\n")

    use_mock_api = len(df) > 60
    
    # Initialize Core Engines
    scorer = IntelligenceScorer(github_token=None, mock_github_api=use_mock_api)
    ac_engine = AntiCheatEngine()
    eng_engine = EngagementEngine()
    kb = SelfLearningKnowledgeBase()

    # --- COMPONENT 2: INTELLIGENCE ---
    print("[Step 2] Processing Intelligence Metrics...")
    df['Base_Score'] = df.get('Technical_Answer', pd.Series(dtype=str)).apply(scorer.calculate_base_score)
    df['GitHub_Score'] = df.get('GitHub_Link', pd.Series(dtype=str)).apply(scorer.validate_github)

    # --- COMPONENT 4: ANTI-CHEAT ---
    print("\n[Step 3] Processing Anti-Cheat Metrics...")
    df['AI_Strikes'] = df.get('Technical_Answer', pd.Series(dtype=str)).apply(ac_engine.score_ai_fingerprints)
    df = ac_engine.detect_copy_rings(df, 'Technical_Answer', similarity_threshold=0.60)

    # Calculate penalties & Tiers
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
    final_df = df.sort_values(by='Final_Score', ascending=False)
    
    # --- COMPONENT 5: SELF-LEARNING ---
    print("\n[Step 4] Logging to Self-Learning Knowledge Base...")
    for _, row in final_df.iterrows():
        kb.log_interaction(row['Name'], row['Technical_Answer'], row['AI_Strikes'], row['Tier'])
        
    insights = kb.analyze_patterns()
    print(f"🧠 AI Insights Recovered: {insights}")
    
    # --- COMPONENT 3: ENGAGEMENT ---
    print("\n[Step 5] Triggering Multiround Engagement Engine...")
    top_candidate = final_df.iloc[0]
    worst_candidate = final_df.iloc[-1]
    
    print("\n✉️ DRAFTING EMAIL TO FAST-TRACK CANDIDATE:")
    tid1, msg1 = eng_engine.analyze_candidate_answer_and_draft_reply(
        top_candidate['Name'], top_candidate['Tier'], top_candidate['Technical_Answer']
    )
    print(f"To: {top_candidate['Email']}\nThread: {tid1}\nBody:\n{msg1}")
    
    print("\n✉️ DRAFTING EMAIL TO REJECTED CANDIDATE:")
    tid2, msg2 = eng_engine.analyze_candidate_answer_and_draft_reply(
        worst_candidate['Name'], worst_candidate['Tier'], worst_candidate['Technical_Answer']
    )
    print(f"To: {worst_candidate['Email']}\nThread: {tid2}\nBody:\n{msg2}")
    
    print("\n☑️ FULL PIPELINE EXECUTION SUCCESSFUL")

if __name__ == "__main__":
    main()
