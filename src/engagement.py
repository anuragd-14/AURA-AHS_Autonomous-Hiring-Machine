import datetime

class EngagementEngine:
    """
    Component 3: Engagement
    Handles multi-round email interactions dynamically mapped to candidate replies.
    """
    def __init__(self):
        # Mocks a structured memory for candidate conversations
        self.active_threads = {}

    def analyze_candidate_answer_and_draft_reply(self, name, tier, original_answer):
        """
        Decision logic: Decides what to email back based on the original response
        or tiering data.
        """
        thread_id = f"THREAD-{name.replace(' ', '').upper()}-{datetime.datetime.now().strftime('%M%S')}"
        
        reply = ""
        action_state = "AWAITING_REPLY"
        
        if "Fast-Track" in tier:
            # Smart follow up
            if "Next.js" in str(original_answer) or "React" in str(original_answer):
                reply = ("Hi " + name + ",\n\nI loved your answer regarding Next.js and frontend scaling. "
                         "Could you elaborate on how you handled bundle sizes in your last project?\n\n- The Hiring AI")
            elif "Kafka" in str(original_answer) or "FastAPI" in str(original_answer):
                reply = ("Hi " + name + ",\n\nYour architecture involving FastAPI is very close to our stack. "
                         "What is your approach to handling dead-letter queues in Kafka?\n\n- The Hiring AI")
            else:
                reply = ("Hi " + name + ",\n\nYour profile stood out to us. We have a technical assignment "
                         "ready for you. When are you free?\n\n- The Hiring AI")
                         
        elif "Reject" in tier:
            # Gentle rejection template without specifics to prevent gaming
            reply = ("Hi " + name + ",\n\nThank you for applying. At this time we are moving forward "
                     "with other candidates whose technical backgrounds more closely match our current needs.\n\n- The Team")
            action_state = "CLOSED"
            
        else:
            # Standard review
            reply = ("Hi " + name + ",\n\nThank you for applying. To help us better evaluate your fit, "
                     "can you provide a link to the codebase you are most proud of?\n\n- The Hiring AI")
            
        self.active_threads[thread_id] = {
            "candidate": name,
            "status": action_state,
            "last_sent": reply
        }
        
        return thread_id, reply

    def process_incoming_email(self, thread_id, candidate_response_text):
        """
        Thread tracking logic
        """
        if thread_id not in self.active_threads:
            return "Error: Orpaned Thread."
            
        context = self.active_threads[thread_id]
        
        # Super simple routing 
        if "?" in candidate_response_text:
            return f"Answer drafted for question: {candidate_response_text}"
        elif "github.com" in candidate_response_text:
            return "Codebase received. Passing to Component 2 Intelligence Engine for review."
        elif len(candidate_response_text.split()) < 5: # Vague answer
            return "Follow up requested: 'Could you please be more specific?'"
        else:
            context["status"] = "PENDING_HUMAN_REVIEW"
            return "Detailed answer received. Pushing to recruiter dashboard."
