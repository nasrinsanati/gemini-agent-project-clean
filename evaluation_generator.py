# evaluation_generator.py
# DESCRIPTION: Generates the standard configuration files required for ADK Evaluation.
# Usage: Modify 'test_cases' and 'eval_config' variables, then run this script
# to create 'test_config.json' and 'integration.evalset.json'.

import json
import os

def generate_evaluation_files():
    # --- 1. Define Evaluation Criteria (Config) ---
    eval_config = {
        "criteria": {
            "tool_trajectory_avg_score": 1.0,  # Strict: Tools must match exactly
            "response_match_score": 0.8,       # Flexible: Responses must be 80% similar
        }
    }

    # --- 2. Define Test Cases (EvalSet) ---
    # Update this list for your specific agent's scenarios
    test_cases = {
        "eval_set_id": "home_automation_tests",
        "eval_cases": [
            {
                "eval_id": "test_01_turn_on_light",
                "conversation": [
                    {
                        "user_content": {
                            "parts": [{"text": "Please turn on the floor lamp in the living room"}]
                        },
                        "final_response": {
                            "parts": [{"text": "Successfully set the floor lamp in the living room to on."}]
                        },
                        "intermediate_data": {
                            "tool_uses": [
                                {
                                    "name": "set_device_status",
                                    "args": {
                                        "location": "living room",
                                        "device_id": "floor lamp",
                                        "status": "ON",
                                    },
                                }
                            ]
                        },
                    }
                ],
            },
            # Add more test cases here...
        ],
    }

    # --- 3. Write Files to Disk ---
    with open("archive_day4_observability/test_config.json", "w") as f:
        json.dump(eval_config, f, indent=2)
    print(f"✅ Generated 'test_config.json'")

    with open("archive_day4_observability/integration.evalset.json", "w") as f:
        json.dump(test_cases, f, indent=2)
    print(f"✅ Generated 'integration.evalset.json'")

if __name__ == "__main__":
    generate_evaluation_files()