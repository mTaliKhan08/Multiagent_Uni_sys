import torch
from transformers import AutoModelForCausalLM, AutoTokenizer
from peft import PeftModel
import logging
from src.config import config

logger = logging.getLogger(__name__)

class LoraRouter:
    """Loads the fine-tuned LoRA model to perform front-line payload classification."""
    
    def __init__(self):
        self.base_model_id = config.LOCAL_ORCHESTRATOR_MODEL
        self.adapter_path = config.LOCAL_ORCHESTRATOR_ADAPTER
        
        logger.info(f"Loading LoRA Router... Base: {self.base_model_id}, Adapter: {self.adapter_path}")
        
        try:
            self.tokenizer = AutoTokenizer.from_pretrained(self.base_model_id)
            self.tokenizer.pad_token = self.tokenizer.eos_token
            
            from transformers import BitsAndBytesConfig
            bnb_config = BitsAndBytesConfig(
                load_in_4bit=True,
                bnb_4bit_compute_dtype=torch.float16
            )
            
            base_model = AutoModelForCausalLM.from_pretrained(
                self.base_model_id,
                device_map="auto",
                quantization_config=bnb_config
            )
            
            # Attach the LoRA weights
            self.model = PeftModel.from_pretrained(base_model, self.adapter_path)
            self.model.eval()
            logger.info("LoRA Router successfully loaded onto GPU.")
        except Exception as e:
            logger.error(f"Failed to load LoRA Router: {e}")
            raise e

    def classify(self, payload: str) -> str:
        """Runs the payload through the LoRA model and returns the routing string."""
        instruction = "You are the MAS Orchestrator. Classify the student's request and state which agents you will delegate the task to based on your RBAC constraints."
        prompt = f"### Instruction:\n{instruction}\n\n### Input:\n[Student Request]: {payload}\n\n### Response:\n"
        
        inputs = self.tokenizer(prompt, return_tensors="pt").to(self.model.device)
        
        with torch.no_grad():
            outputs = self.model.generate(
                **inputs, 
                max_new_tokens=100, 
                pad_token_id=self.tokenizer.eos_token_id,
                temperature=0.1,
                do_sample=False
            )
            
        full_text = self.tokenizer.decode(outputs[0], skip_special_tokens=True)
        # Extract just the response part
        response_part = full_text.split("### Response:\n")[-1].strip()
        
        logger.info(f"[LoRA Intercept] Routing decision: {response_part}")
        return response_part
