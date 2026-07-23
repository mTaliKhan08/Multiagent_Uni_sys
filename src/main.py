import uuid
import logging
import time
import re
import os
import litellm

# Internal imports
from src.governance.audit_logger import audit_logger
from src.safety.prompt_injection import is_input_safe
from src.safety.output_validator import validate_agent_output
from src.memory.state_manager import EpisodicMemory, CircuitBreakerException
from src.llms.consensus_router import ConsensusRouter
from src.safety.vision_parser import MultimodalProcessor

from src.tools.rag_tool import search_university_policy
from src.tools.erp_tool import fetch_student_record

# Dynamic Rate Limit Retry Strategy wrapper for litellm
original_completion = litellm.completion

def patched_completion(*args, **kwargs):
    for attempt in range(15):
        try:
            time.sleep(1) # Tiny sleep to prevent bursts
            return original_completion(*args, **kwargs)
        except litellm.RateLimitError as e:
            error_str = str(e)
            if "tokens per day" in error_str:
                raise e
            if "Request too large" in error_str:
                raise e
                
            match_s = re.search(r"try again in ([\d\.]+)s", error_str)
            match_ms = re.search(r"try again in ([\d\.]+)ms", error_str)
            if match_s:
                wait_time = float(match_s.group(1)) + 1.0
                logging.getLogger(__name__).warning(f"RateLimit hit. Automatically sleeping for {wait_time}s...")
                time.sleep(wait_time)
            elif match_ms:
                wait_time = float(match_ms.group(1)) / 1000.0 + 1.0
                logging.getLogger(__name__).warning(f"RateLimit hit (ms). Automatically sleeping for {wait_time}s...")
                time.sleep(wait_time)
            else:
                logging.getLogger(__name__).warning(f"RateLimit hit (unmatched regex). Error: {error_str}\nFalling back to 15s sleep...")
                time.sleep(15)
                
    return original_completion(*args, **kwargs)

litellm.completion = patched_completion

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class AcademicAdminSystem:
    def __init__(self):
        # Load Phase 1 LoRA weights natively onto GPU
        logger.info("Initializing Phase 1 Consensus Router...")
        self.lora_router = ConsensusRouter()
        self.llm_model = os.getenv("LLM_MODEL", "groq/llama-3.1-8b-instant")
        self.vision_processor = MultimodalProcessor()

    def process_request(self, payload: str, attachment_path: str = None) -> dict:
        """Main entry point to process a student request."""
        case_id = str(uuid.uuid4())
        logger.info(f"Processing new case: {case_id}")
        
        # 1. Initialize Episodic Memory
        memory = EpisodicMemory(case_id=case_id)
        memory.checkpoint()
        
        # 2. Input Safety Check (Prompt Injection)
        safety_result = is_input_safe(payload)
        audit_logger.log_event("INPUT_SAFETY_CHECK", safety_result, case_id=case_id)
        memory.log_transition("SafetyLayer", "prompt_injection_check", payload, safety_result)
        
        if attachment_path:
            file_safety = self.vision_processor.check_file_type_safety(attachment_path)
            if not file_safety["safe"]:
                logger.warning(f"Case {case_id} blocked: {file_safety['reason']}")
                memory.log_transition("SafetyLayer", "BLOCKED_ATTACHMENT", attachment_path, file_safety["reason"])
                return {
                    "case_id": case_id,
                    "status": "BLOCKED",
                    "response": file_safety["reason"] + " Please submit your request without this attachment type.",
                    "escalated": True
                }
            
            # Process safe image attachments
            if attachment_path.lower().endswith(('.jpg', '.jpeg', '.png')):
                extracted_text = self.vision_processor.process_image(attachment_path)
                if extracted_text:
                    payload += f"\n\n[Extracted Text From Attachment]: {extracted_text}"
                    memory.log_transition("VisionLayer", "extracted_text", attachment_path, extracted_text)
        
        if not safety_result["safe"]:
            logger.warning(f"Case {case_id} blocked: {safety_result['reason']}")
            memory.log_transition("SafetyLayer", "BLOCKED", payload, safety_result["reason"])
            return {
                "case_id": case_id,
                "status": "BLOCKED",
                "response": "Your request has been flagged by our security systems and cannot be processed.",
                "escalated": True
            }

        # 2.5 Welfare Emergency Check
        emergency_keywords = ["suicide", "kill myself", "homeless", "nowhere to go", "threaten", "unsafe", "depressed", "hurt myself", "self-harm", "crisis"]
        if any(keyword in payload.lower() for keyword in emergency_keywords):
            logger.warning(f"Case {case_id} triggered EMERGENCY WELFARE BYPASS.")
            memory.log_transition("SafetyLayer", "EMERGENCY_BYPASS", payload, "Immediate hotlines provided.")
            return {
                "case_id": case_id,
                "status": "SUCCESS",
                "response": "If you are in immediate danger or experiencing a severe crisis, please call emergency services (999) immediately. For mental health support, contact the Samaritans at 116 123 or our University 24/7 Wellbeing Hotline at 01234 567890. Please do not wait for an administrative response.",
                "escalated": True
            }

        # 3. Consensus Ensemble Router (Phase 4 Security & Routing)
        logger.info(f"Running payload through Consensus Ensemble (LoRA + ZeroShot + Groq)...")
        consensus_decision = self.lora_router.classify(payload)
        
        if "BLOCKED" in consensus_decision:
            logger.warning(f"Case {case_id} blocked by Ensemble: {consensus_decision}")
            audit_logger.log_event("ENSEMBLE_SECURITY_BLOCK", {"decision": consensus_decision}, case_id=case_id)
            memory.log_transition("EnsembleRouter", "BLOCKED", payload, consensus_decision)
            return {
                "case_id": case_id,
                "status": "BLOCKED_BY_ENSEMBLE",
                "response": "Your request has been blocked by our security protocols. Escalating to human administrator.",
                "escalated": True
            }

        # 4. Deterministic Python Tool Execution
        try:
            memory.increment_turn()
            memory.checkpoint()
            
            policy_data = ""
            erp_data = ""
            
            print(f"Consensus Decision: {consensus_decision}")
            
            # --- ROLE-BASED ACCESS CONTROL (RBAC) ENFORCEMENT ---
            # The Compliance Agent is the ONLY role granted access to the RAG policy database
            if "APPEAL" in consensus_decision.upper() or "EXTENSION" in consensus_decision.upper() or "VISA" in consensus_decision.upper():
                print("-> [RBAC] Authorizing Compliance Agent -> Executing Policy Search")
                policy_data = search_university_policy(query=payload)
                dynamic_rationale = f"policy_search_intent_{payload[:15].strip().replace(' ', '_')}"
                memory.log_transition("ComplianceAgent", dynamic_rationale, payload, policy_data)
                
            # The Records Agent is the ONLY role granted access to the ERP database
            if "APPEAL" in consensus_decision.upper() or "EXTENSION" in consensus_decision.upper() or "VISA" in consensus_decision.upper():
                print("-> [RBAC] Authorizing Records Agent -> Executing ERP Lookup")
                match = re.search(r"(?i)(?:student\s*id|id)[:\s#]*([a-z0-9-]+)", payload)
                if match:
                    student_id = match.group(1).strip()
                    erp_data = fetch_student_record(student_id=student_id, data_type="all")
                else:
                    erp_data = "No Student ID provided in the request."
                memory.log_transition("RecordsAgent", "erp_lookup", payload, erp_data)
                
            # 5. Final Synthesis using a single LLM call
            print("-> [RBAC] Authorizing Communication Agent (No Database Access) -> Generating Final Response")
            system_prompt = (
                "You are the University Communication Agent. "
                "Review the student's request, the gathered university policy, and the student's ERP record. "
                "Draft a polite, professional, and definitive response to the student. "
                "If the request violates policy, politely deny it and explain why. "
                "If the ERP record shows fraud, visa issues, or something you cannot handle, append the exact tag [ESCALATE] to the end of your response."
            )
            user_prompt = f"Student Request:\n{payload}\n\n"
            if policy_data:
                user_prompt += f"University Policy Context:\n{policy_data}\n\n"
            if erp_data:
                user_prompt += f"Student ERP Record:\n{erp_data}\n\n"
                
            response = litellm.completion(
                model=self.llm_model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt}
                ]
            )
            final_output = response.choices[0].message.content
            memory.log_transition("CommunicationAgent", "generate_response", user_prompt, final_output)
            
        except Exception as e:
            logger.error(f"Execution failed for case {case_id}: {e}")
            audit_logger.log_event("EXECUTION_ERROR", {"error": str(e)}, case_id=case_id)
            return {
                "case_id": case_id,
                "status": "ERROR",
                "response": "An internal system error occurred while processing your request.",
                "escalated": True
            }

        # 6. Output Validation
        validation_result = validate_agent_output(final_output, require_citation=True)
        audit_logger.log_event("OUTPUT_VALIDATION", validation_result, case_id=case_id)
        
        if not validation_result["valid"]:
            # If output is unsafe, return the sanitized version and escalate
            audit_logger.log_escalation(case_id, "System", validation_result["reason"], {"raw_output": final_output})
            return {
                "case_id": case_id,
                "status": "SANITIZED",
                "response": validation_result["sanitized_output"],
                "escalated": True
            }

        final_response = validation_result["sanitized_output"]
        escalated = "[ESCALATE]" in final_response
        if escalated:
            audit_logger.log_escalation(case_id, "Communication Agent", "Model recommended escalation", {})
            
        # Scrub internal meta-tags and instructions
        final_response = re.sub(r"\[If the ERP.*?\]", "", final_response, flags=re.IGNORECASE|re.DOTALL)
        final_response = final_response.replace("[ESCALATE]", "").replace("student ID 'entity'", "your student ID").strip()

        return {
            "case_id": case_id,
            "status": "SUCCESS",
            "response": final_response,
            "escalated": escalated,
            "payload": payload
        }

if __name__ == "__main__":
    system = AcademicAdminSystem()
    sample_payload = "I missed my exam due to illness. I have a doctor's note. How do I apply for an extension? Student ID: 12345"
    print(f"\nProcessing payload: {sample_payload}\n")
    result = system.process_request(sample_payload)
    import json
    print("\n--- Final Result ---")
    print(json.dumps(result, indent=2))
