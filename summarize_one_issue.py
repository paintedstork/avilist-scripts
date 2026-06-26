#!/usr/bin/env python3

import json
import sys
from pathlib import Path

from openai import OpenAI

PROMPT_FILE = "prompt.txt"
APIKEY_FILE = "openai_api_key.txt"
SCHEMA_FILE = "avilist_decision_schema.json"

def main():

    if len(sys.argv) != 2:
        print(f"Usage: {sys.argv[0]} <issue.md>")
        sys.exit(1)

    input_md = Path(sys.argv[1])

    if not input_md.exists():
        print(f"Error: {input_md} does not exist.")
        sys.exit(1)

    output_dir = Path("summaries")
    output_dir.mkdir(exist_ok=True)

    raw_dir = Path("raw_responses")
    raw_dir.mkdir(exist_ok=True)

    output_json = output_dir / (input_md.stem + ".json")
    output_raw = raw_dir / (input_md.stem + ".txt")

    # Read API key
    with open(APIKEY_FILE, encoding="utf-8") as f:
        api_key = f.read().strip()

    client = OpenAI(api_key=api_key)

    # Read prompt
    with open(PROMPT_FILE, encoding="utf-8") as f:
        prompt = f.read()

    # Read schema
    with open(SCHEMA_FILE, encoding="utf-8") as f:
        schema = json.load(f)

    # Read markdown
    with open(input_md, encoding="utf-8") as f:
        markdown = f.read()

    print(f"Submitting {input_md.name}...")

    try:
        response = client.responses.create(

            model="gpt-5.5",

            input=[
                {
                    "role": "system",
                    "content": prompt
                },
                {
                    "role": "user",
                    "content":
                        f"Issue filename: {input_md.name}\n\n"
                        f"{markdown}"
                }
            ],

            text={
                "format": {
                    "type": "json_schema",
                    "name": "avilist_decision",
                    "schema": schema,
                    "strict": True
                }
            }
        )
    except Exception as e:
        print(e)
        sys.exit(1)

    if getattr(response, "refusal", None):
        print(response.refusal)

    result = response.output_text

    # Save raw response
    with open(output_raw, "w", encoding="utf-8") as f:
        f.write(result)

    # Validate JSON
    try:
        data = json.loads(result)
    except json.JSONDecodeError as e:
        print("\nERROR: Model did not return valid JSON.")
        print(e)
        print(f"\nRaw response saved to: {output_raw}")
        sys.exit(1)

    # Save pretty JSON
    with open(output_json, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)

    print(f"\nSaved JSON : {output_json}")
    print(f"Saved Raw  : {output_raw}")


if __name__ == "__main__":
    main()