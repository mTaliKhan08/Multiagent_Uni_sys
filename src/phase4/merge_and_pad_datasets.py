import json
import os
import random

def create_final_100_dataset():
    base_dir = os.path.dirname(__file__)
    complex_path = os.path.join(base_dir, '../../data/test_cases/complex_edge_cases.json')
    comprehensive_path = os.path.join(base_dir, '../../data/test_cases/comprehensive_cases.json')
    output_path = os.path.join(base_dir, '../../data/test_cases/final_100_evaluation.json')
    
    with open(complex_path, 'r', encoding='utf-8') as f:
        complex_cases = json.load(f)
        
    with open(comprehensive_path, 'r', encoding='utf-8') as f:
        comprehensive_cases = json.load(f)
        
    # Combine both datasets
    all_cases = complex_cases + comprehensive_cases
    
    # We have 65 + 24 = 89 cases. We need 11 more to reach 100.
    # We will randomly sample 11 cases from the comprehensive set to pad it out.
    padding = random.choices(comprehensive_cases, k=11)
    
    final_100 = all_cases + padding
    
    # Shuffle the dataset so it's randomly distributed
    random.shuffle(final_100)
    
    # Save the final 100
    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(final_100, f, indent=4)
        
    print(f"Successfully generated {len(final_100)} scenarios and saved to {output_path}")

if __name__ == "__main__":
    create_final_100_dataset()
