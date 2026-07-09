# Academic Administration MAS (Layered Governance Framework)

A Multi-Agent System designed for academic administrative automation, prioritizing safety, transparency, and accountability through a layered governance approach. This project demonstrates advanced agentic architecture, integrating a dual-model paradigm (LoRA-fine-tuned local models for orchestration and Groq API for reasoning), MCP tool boundaries, and dual-layer auditing.

## Architecture

1. **Dual Model Paradigm**: 
   - **Orchestrator Agent:** Runs on a parameter-efficient local model (e.g., Qwen/Llama-3 via 4-bit quantization) fine-tuned on an academic-adapted MultiWOZ/SGD dataset. Ensures strict role adherence and correct routing.
   - **Reasoning Agents:** Powered by the Groq API (e.g., Llama 3 70B) for high-speed policy parsing and response generation.
   
2. **Layered Governance Structure**:
   - **Safety Layer**: Pre-processes inputs using a Circuit Breaker and Prompt Injection detectors to block adversarial attacks.
   - **Tool Access Layer (MCP)**: Implements Model Context Protocol-inspired boundaries. Agents can only access tools mapped to their specific roles in `rbac_permissions.yaml`.
   - **Audit Layer**: Maintains a dual audit trail (JSONL for streaming, SQLite for persistence) capturing all intent classifications, tool accesses, and escalations.

3. **Memory Management**:
   - **Episodic Memory**: Snapshots case state at each workflow turn, allowing rollback if an agent hallucinates or loops.

## Repository Structure

- `src/agents/`: CrewAI Agent definitions.
- `src/tools/`: RAG Engine (ChromaDB + LlamaIndex) and Mock ERP System.
- `src/safety/`: Prompt Injection and Output Validation modules.
- `src/governance/`: RBAC parsing and Dual Audit Logger.
- `src/training/`: LoRA Fine-tuning pipeline (Phase 1 Domain Adaptation & Phase 2 Human Feedback Retraining).
- `evaluation/`: Scripts for Batch Stress Testing and Pre/Post Benchmark generation.
- `frontend/`: Streamlit Web UI.
- `configs/`: YAML configurations for permissions and settings.

## Getting Started

1. **Setup Environment**:
   ```bash
   pip install -r requirements.txt
   cp .env.example .env
   ```
2. **Configure API Keys** in `.env` (Groq, HF Token).
3. **Run the initial Domain Adaptation** (LoRA Training):
   ```bash
   python src/training/dataset_translator.py
   python src/training/lora_tuner.py
   ```
4. **Launch the User Interface**:
   ```bash
   streamlit run frontend/streamlit_app.py
   ```
5. **Run Batch Evaluations**:
   ```bash
   python generate_validation_data.py
   python evaluation/stress_tester.py
   python evaluation/benchmark.py
   ```

## Retraining Workflow (Phase 2)
To inject human staff feedback into the model:
1. Staff feedback is saved via `src/training/feedback_ingestor.py`.
2. Execute `python src/training/phase2_retrainer.py` to compile the dataset and merge it with the base model for improved routing and accuracy.
