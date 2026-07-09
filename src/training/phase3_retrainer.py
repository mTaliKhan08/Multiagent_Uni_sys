import os
import sys

# Add project root to path so relative imports work when run directly
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..')))

from src.training.lora_tuner import InitialLoRATuner

def run_phase_3_retraining():
    """Runs Phase 3 LoRA fine-tuning on synthetic adversarial data."""
    dataset_path = "data/training/phase3_synthetic.jsonl"
    output_dir = "models/adapters/phase3_final_lora"
    
    if not os.path.exists(dataset_path):
        print(f"Error: Dataset {dataset_path} not found.")
        return

    print("--- Starting Phase 3 LoRA Retraining (Adversarial Data) ---")
    
    tuner = InitialLoRATuner(
        dataset_path=dataset_path,
        output_dir=output_dir
    )
    
    # Train the new adapter
    tuner.train()
    print(f"Phase 3 Retraining complete. Output saved to {output_dir}")

if __name__ == "__main__":
    run_phase_3_retraining()
