import json
import os

class StaffFeedbackIngestor:
    """Ingests human staff review feedback to create a targeted retraining dataset."""
    
    def __init__(self, feedback_file="data/human_review/staff_feedback.json"):
        self.feedback_file = feedback_file
        self.retraining_dataset_path = "data/training/phase2_retraining.jsonl"
        
    def save_feedback(self, case_id: str, payload: str, correct_action: str, staff_comments: str):
        """Saves individual feedback from staff."""
        os.makedirs(os.path.dirname(self.feedback_file), exist_ok=True)
        
        feedback = {
            "case_id": case_id,
            "payload": payload,
            "correct_action": correct_action,
            "staff_comments": staff_comments
        }
        
        # In a real app this would be a DB insert
        try:
            with open(self.feedback_file, "a", encoding="utf-8") as f:
                f.write(json.dumps(feedback) + "\n")
        except Exception as e:
            print(f"Error saving feedback: {e}")

    def generate_retraining_dataset(self):
        """Compiles the human feedback into an instruction dataset for Phase 2 LoRA."""
        if not os.path.exists(self.feedback_file):
            print("No staff feedback found.")
            return
            
        os.makedirs(os.path.dirname(self.retraining_dataset_path), exist_ok=True)
        
        count = 0
        with open(self.feedback_file, "r") as infile, open(self.retraining_dataset_path, "w") as outfile:
            for line in infile:
                if not line.strip(): continue
                data = json.loads(line)
                
                # Format for LoRA training
                record = {
                    "instruction": "You are the MAS Orchestrator. Classify the student's request and state which agents you will delegate the task to based on your RBAC constraints.",
                    "input": f"[Student Request]: {data['payload']}",
                    "output": data["correct_action"]
                }
                outfile.write(json.dumps(record) + "\n")
                count += 1
                
        print(f"Generated {count} records for Phase 2 Retraining at {self.retraining_dataset_path}")

if __name__ == "__main__":
    ingestor = StaffFeedbackIngestor()
    # Mocking some staff feedback for demonstration
    ingestor.save_feedback(
        "VAL_0012", 
        "I need a letter for the bank regarding my student status.", 
        "I will route this to the Scheduling Agent to look up the student's ERP record and verify enrollment status.",
        "System originally rejected this as general info. It should be an ERP lookup."
    )
    ingestor.generate_retraining_dataset()
