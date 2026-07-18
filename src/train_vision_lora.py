import os
import json
import torch
from torch.utils.data import Dataset, DataLoader
from PIL import Image
from transformers import AutoProcessor, AutoModelForCausalLM
from torch.optim import AdamW
from peft import LoraConfig, get_peft_model
from tqdm import tqdm

# Constants
PROJECT_DIR = r"E:\Assignments - Projects\MAS\Multiagent_Uni_sys"
DATA_DIR = os.path.join(PROJECT_DIR, "data", "multimodal_training")
MODEL_ID = "microsoft/Florence-2-base"

class FunsdDataset(Dataset):
    def __init__(self, jsonl_file, processor):
        self.data = []
        with open(jsonl_file, 'r') as f:
            for line in f:
                self.data.append(json.loads(line))
        self.processor = processor

    def __len__(self):
        return len(self.data)

    def __getitem__(self, idx):
        item = self.data[idx]
        image = Image.open(item['image_path']).convert("RGB").resize((768, 768))
        text = item['text']
        
        inputs = self.processor(text="<OCR>", images=image, return_tensors="pt")
        
        # Add labels (the target text)
        labels = self.processor.tokenizer(text, return_tensors="pt").input_ids
        
        return {
            "input_ids": inputs.input_ids.squeeze(),
            "pixel_values": inputs.pixel_values.squeeze(),
            "labels": labels.squeeze()
        }

def train_lora():
    print(f"Loading {MODEL_ID} for LoRA Fine-Tuning...")
    
    device = "cuda" if torch.cuda.is_available() else "cpu"
    print(f"Using device: {device}")
    
    processor = AutoProcessor.from_pretrained(MODEL_ID, trust_remote_code=True)
    model = AutoModelForCausalLM.from_pretrained(MODEL_ID, trust_remote_code=True)
    
    # Configure LoRA for 6GB VRAM constraint
    config = LoraConfig(
        r=8,
        lora_alpha=16,
        target_modules=["q_proj", "v_proj"],
        lora_dropout=0.05,
        bias="none",
    )
    
    model = get_peft_model(model, config)
    model.print_trainable_parameters()
    model.to(device)
    
    # Load synthetic dataset for fast proof-of-concept execution
    print("Loading datasets...")
    train_dataset = FunsdDataset(os.path.join(DATA_DIR, "synthetic_subset.jsonl"), processor)
    train_loader = DataLoader(train_dataset, batch_size=1, shuffle=True)
    
    optimizer = AdamW(model.parameters(), lr=5e-5)
    
    epochs = 1
    print(f"Starting training loop for {epochs} epoch(s)...")
    model.train()
    
    for epoch in range(epochs):
        total_loss = 0
        for batch in tqdm(train_loader, desc=f"Epoch {epoch+1}"):
            input_ids = batch["input_ids"].to(device)
            pixel_values = batch["pixel_values"].to(device, dtype=model.dtype)
            labels = batch["labels"].to(device)
            
            outputs = model(input_ids=input_ids, pixel_values=pixel_values, labels=labels)
            loss = outputs.loss
            
            loss.backward()
            optimizer.step()
            optimizer.zero_grad()
            
            total_loss += loss.item()
            
        print(f"Epoch {epoch+1} completed. Average Loss: {total_loss / len(train_loader):.4f}")
        
    save_path = os.path.join(PROJECT_DIR, "models", "florence2-lora-funsd")
    os.makedirs(save_path, exist_ok=True)
    print(f"Saving LoRA weights to {save_path}...")
    model.save_pretrained(save_path)
    print("Training complete!")

if __name__ == "__main__":
    train_lora()
