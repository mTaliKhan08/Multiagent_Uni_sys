import os
import logging
import torch
from transformers import AutoProcessor, AutoModelForCausalLM
from PIL import Image

logger = logging.getLogger(__name__)

class MultimodalProcessor:
    def __init__(self, model_id="microsoft/Florence-2-base"):
        self.model_id = model_id
        self.processor = None
        self.model = None
        self.is_loaded = False
        
    def load_model(self):
        if not self.is_loaded:
            logger.info(f"Loading {self.model_id} for multimodal extraction...")
            try:
                import transformers
                if hasattr(transformers, "cache_utils") and hasattr(transformers.cache_utils, "EncoderDecoderCache"):
                    transformers.cache_utils.EncoderDecoderCache.__getitem__ = lambda self, idx: None
                    
                self.processor = AutoProcessor.from_pretrained(self.model_id, trust_remote_code=True)
                device = "cuda" if torch.cuda.is_available() else "cpu"
                
                lora_path = os.path.join(os.path.dirname(__file__), "..", "..", "models", "florence2-lora-funsd")
                if os.path.exists(lora_path):
                    logger.info("Loading fine-tuned LoRA weights for Florence-2...")
                    from peft import PeftModel
                    base_model = AutoModelForCausalLM.from_pretrained(self.model_id, trust_remote_code=True)
                    self.model = PeftModel.from_pretrained(base_model, lora_path)
                else:
                    self.model = AutoModelForCausalLM.from_pretrained(self.model_id, trust_remote_code=True)
                
                if hasattr(self.model, "config"):
                    self.model.config.use_legacy_cache = True
                elif hasattr(self.model, "base_model") and hasattr(self.model.base_model, "config"):
                    self.model.base_model.config.use_legacy_cache = True
                    
                self.is_loaded = True
            except Exception as e:
                logger.error(f"Failed to load multimodal model: {e}")
                self.is_loaded = False
                
    def check_file_type_safety(self, file_path: str) -> dict:
        """
        Check if the file is a compressed or executable attachment.
        """
        _, ext = os.path.splitext(file_path.lower())
        escalation_extensions = ['.zip', '.rar', '.7z', '.exe', '.bat', '.sh', '.mp4', '.avi', '.mov']
        
        if ext in escalation_extensions:
            return {
                "safe": False,
                "reason": f"Attachment of type {ext} detected. These file types are restricted for security reasons.",
                "escalated": True
            }
            
        return {"safe": True}

    def process_image(self, image_path: str) -> str:
        """
        Run Florence-2 OCR on the provided image and return extracted text.
        """
        if not os.path.exists(image_path):
            return ""
            
        try:
            self.load_model()
            if not self.model:
                return "[Error: Vision model unavailable]"
                
            image = Image.open(image_path).convert("RGB").resize((768, 768))
                
            task_prompt = "<OCR>"
            inputs = self.processor(text=task_prompt, images=image, return_tensors="pt")
            
            generated_ids = self.model.generate(
                input_ids=inputs["input_ids"].to(self.model.device),
                pixel_values=inputs["pixel_values"].to(self.model.device, dtype=self.model.dtype),
                max_new_tokens=256,
                early_stopping=False,
                do_sample=False,
                num_beams=1,
            )
            generated_text = self.processor.batch_decode(generated_ids, skip_special_tokens=False)[0]
            parsed_answer = self.processor.post_process_generation(
                generated_text, 
                task=task_prompt, 
                image_size=(image.width, image.height)
            )
            return parsed_answer.get("<OCR>", "")
            
        except Exception as e:
            import traceback
            traceback.print_exc()
            logger.error(f"Error during image processing: {e}")
            return f"[Error extracting text from image: {str(e)}]"
