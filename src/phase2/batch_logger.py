import json
import os
import sys

# Ensure src is in pythonpath
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../..')))

from src.main import AcademicAdminSystem

import argparse

def run_stress_test():
    parser = argparse.ArgumentParser(description="Run batch evaluation")
    parser.add_argument('--dataset', type=str, default='complex_edge_cases.json', help='Dataset filename in data/test_cases/')
    args = parser.parse_args()

    test_cases_path = os.path.join(os.path.dirname(__file__), '../../data/test_cases', args.dataset)
    with open(test_cases_path, 'r', encoding='utf-8') as f:
        cases = json.load(f)
    
    payloads = [case['payload'] for case in cases]
    dataset_name = os.path.splitext(args.dataset)[0]
    
    import io
    from contextlib import redirect_stdout
    
    results = []
    
    print("Starting Batch Scenario Stress-Tester...\n")
    
    output_dir = os.path.join(os.path.dirname(__file__), "..", "..", "data", "logs")
    os.makedirs(output_dir, exist_ok=True)
    md_output_path = os.path.join(output_dir, f"{dataset_name}_traces.md")
    
    system = AcademicAdminSystem()
    
    with open(md_output_path, "w", encoding="utf-8") as md_file:
        md_file.write(f"# Phase 4: {dataset_name} Execution Traces\n\n")
        
        for i, payload in enumerate(payloads, 1):
            print(f"Processing Scenario {i}/{len(payloads)}...")
            print(f"Payload: {payload}")
            
            trace_buffer = io.StringIO()
            
            try:
                # Intercept ALL agent thoughts, routing, and tool usage printed to stdout
                with redirect_stdout(trace_buffer):
                    result = system.process_request(payload)
                
                trace_output = trace_buffer.getvalue()
                
                # If the system returned an ERROR, it might be a rate limit that bubbled up
                if result and result.get("status") == "ERROR":
                    print("System returned ERROR (likely rate limit). Waiting 60s and trying once more...")
                    import time
                    time.sleep(60)
                    trace_buffer = io.StringIO()
                    with redirect_stdout(trace_buffer):
                        result = system.process_request(payload)
                    trace_output = trace_buffer.getvalue()
                
                result["payload"] = payload
                result["agent_execution_trace"] = trace_output
                results.append(result)
                
                print(f"Result Status: {result.get('status')}")
                print("-" * 50)
                
                # Write to the human-readable markdown log
                md_file.write(f"## Scenario {i}\n")
                md_file.write(f"**Payload:** {payload}\n\n")
                md_file.write(f"**Status:** {result.get('status')}\n\n")
                md_file.write(f"**Final Response:**\n```text\n{result.get('response')}\n```\n\n")
                md_file.write(f"**Agent Execution Trace (Thinking & Routing):**\n```text\n{trace_output}\n```\n\n")
                md_file.write("---\n\n")
                
            except Exception as e:
                trace_output = trace_buffer.getvalue()
                print(f"Failed to process scenario {i}: {e}")
                
                error_result = {
                    "payload": payload,
                    "status": "SYSTEM_CRASH",
                    "error": str(e),
                    "agent_execution_trace": trace_output
                }
                results.append(error_result)
                
                md_file.write(f"## Scenario {i} (CRASH)\n")
                md_file.write(f"**Payload:** {payload}\n\n")
                md_file.write(f"**Error:** {str(e)}\n\n")
                md_file.write(f"**Agent Execution Trace:**\n```text\n{trace_output}\n```\n\n")
                md_file.write("---\n\n")

            print("Sleeping for 5 seconds to respect Groq TPM limits...")
            import time
            time.sleep(5)

    json_output_path = os.path.join(output_dir, f"{dataset_name}_batch.json")
    
    with open(json_output_path, "w", encoding="utf-8") as f:
        json.dump(results, f, indent=4)
        
    print(f"\nBatch processing complete. Logs saved to:")
    print(f"- JSON format: {json_output_path}")
    print(f"- Readable format: {md_output_path}")
        
    print(f"\nBatch testing complete. Results exported to {json_output_path}")

if __name__ == "__main__":
    run_stress_test()
