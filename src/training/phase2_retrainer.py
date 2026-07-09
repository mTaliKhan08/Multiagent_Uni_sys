import os
import sys

# Fix #3: Add project root to path so relative imports work when run directly
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..')))

from src.training.lora_tuner import InitialLoRATuner

def run_phase_2_retraining():
    """Runs Phase 2 LoRA fine-tuning on human feedback data."""
    dataset_path = "data/training/phase2_retraining.jsonl"
    output_dir = "models/adapters/phase2_feedback_lora"
    
    if not os.path.exists(dataset_path):
        print(f"Error: Dataset {dataset_path} not found. Run feedback_ingestor.py first.")
        return

    print("--- Starting Phase 2 LoRA Retraining (Staff Feedback) ---")
    
    # We resume training from the initial base model, but we would ideally load the Phase 1 
    # adapter first if we wanted continuous tuning. For simplicity in this script, 
    # we initialize the tuner with the Phase 2 dataset.
    
    tuner = InitialLoRATuner(
        dataset_path=dataset_path,
        output_dir=output_dir
    )
    
    # NOTE: In a production environment, you would use PeftModel.from_pretrained 
    # to load the 'initial_domain_lora' adapter, merge it, and then train again.
    
    tuner.train()
    print(f"Phase 2 Retraining complete. Output saved to {output_dir}")

if __name__ == "__main__":
    run_phase_2_retraining()
