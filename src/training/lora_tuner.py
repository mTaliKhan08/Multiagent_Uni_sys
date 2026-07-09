import os
import torch
from datasets import load_dataset
from transformers import (
    AutoModelForCausalLM,
    AutoTokenizer,
    BitsAndBytesConfig
)
from peft import LoraConfig, prepare_model_for_kbit_training
from trl import SFTTrainer, SFTConfig

class InitialLoRATuner:
    """Handles the initial domain-adaptation LoRA fine-tuning for the Orchestrator."""
    def __init__(self, 
                 model_id="Qwen/Qwen1.5-1.8B", 
                 dataset_path="data/training/initial_lora_dataset.jsonl",
                 output_dir="models/adapters/initial_domain_lora"):
        self.model_id = model_id
        self.dataset_path = dataset_path
        self.output_dir = output_dir

    def format_instruction(self, example):
        """Formats the dataset into a standard prompt template."""
        text = f"### Instruction:\n{example['instruction']}\n\n### Input:\n{example['input']}\n\n### Response:\n{example['output']}"
        return {"text": text}

    def train(self):
        print(f"Loading dataset from {self.dataset_path}...")
        dataset = load_dataset("json", data_files=self.dataset_path, split="train")
        dataset = dataset.map(self.format_instruction)

        # Fix #10: Add train/val split to detect overfitting
        split = dataset.train_test_split(test_size=0.1, seed=42)
        train_dataset = split["train"]
        eval_dataset = split["test"]
        print(f"Dataset split: {len(train_dataset)} train, {len(eval_dataset)} eval")

        print("Configuring 4-bit quantization for 6GB VRAM constraints...")
        bnb_config = BitsAndBytesConfig(
            load_in_4bit=True,
            bnb_4bit_use_double_quant=True,
            bnb_4bit_quant_type="nf4",
            bnb_4bit_compute_dtype=torch.bfloat16 if torch.cuda.is_bf16_supported() else torch.float16
        )

        print(f"Loading base model {self.model_id}...")
        model = AutoModelForCausalLM.from_pretrained(
            self.model_id,
            quantization_config=bnb_config,
            device_map="auto"
        )
        model = prepare_model_for_kbit_training(model)

        tokenizer = AutoTokenizer.from_pretrained(self.model_id)
        tokenizer.pad_token = tokenizer.eos_token

        print("Setting up LoRA configuration...")
        peft_config = LoraConfig(
            r=8,
            lora_alpha=16,
            target_modules=["q_proj", "v_proj", "k_proj", "o_proj"],
            lora_dropout=0.05,
            bias="none",
            task_type="CAUSAL_LM"
        )

        training_args = SFTConfig(
            output_dir=self.output_dir,
            per_device_train_batch_size=2,
            gradient_accumulation_steps=4,
            optim="paged_adamw_32bit",
            save_steps=50,
            logging_steps=10,
            learning_rate=2e-4,
            max_steps=100,  # Short run for demonstration
            fp16=not torch.cuda.is_bf16_supported(),
            bf16=torch.cuda.is_bf16_supported(),
            max_grad_norm=0.3,
            warmup_ratio=0.03,
            lr_scheduler_type="constant",
            dataset_text_field="text",
            max_length=512,
            eval_strategy="steps",
            eval_steps=25,
        )

        print("Initializing SFT Trainer...")
        trainer = SFTTrainer(
            model=model,
            train_dataset=train_dataset,
            eval_dataset=eval_dataset,
            peft_config=peft_config,
            processing_class=tokenizer,
            args=training_args,
        )

        print("Starting Initial Domain Adaptation Training...")
        trainer.train()

        print(f"Saving final adapter to {self.output_dir}...")
        trainer.model.save_pretrained(self.output_dir)
        tokenizer.save_pretrained(self.output_dir)
        print("Training complete!")

if __name__ == "__main__":
    tuner = InitialLoRATuner()
    tuner.train()
