#!/usr/bin/env python3

import csv
import json
from pathlib import Path

INPUT_DIR = Path("summaries")
OUTPUT_CSV = "English-names_2026.csv"

FIELDNAMES = [
    "SourceFile",
    "ScientificName",
    "OldEnglishName",
    "NewEnglishName",
    "Status",
    "Action",
    "Reason",
    "ClosingSummary",
    "DecisionDate",
    "ProposalType",
    "TargetTaxonomy",
    "Avilist",
    "Clements",
    "BirdLife",
    "IOC",
    "Vote",
    "VotesFor",
    "VotesAgainst",
    "Abstain",
    "NotVoted",
    "VoteSource",
    "ForVoters",
    "AgainstVoters",
    "AbstainVoters",
    "NotVotedVoters",
    "ImplementationAuthority",
    "ImplementationVersion",
    "ImplementedName",
    "ImplementationNotes",
    "GitHubIssue",
    "GitHubTitle",
    "GitHubURL",
    "GitHubLabels",
    "GitHubClosedBy",
    "GitHubCreated",
    "GitHubClosed",
]


def csv_row(obj):

    decision = obj.get("decision", {})
    proposal = obj.get("proposal", {})
    vote = obj.get("vote") or {}
    implementation = obj.get("implementation", {})
    github = obj.get("github", {})

    authorities = proposal.get("current_authorities", {})
    voters = vote.get("voters", {})

    return {

        "ScientificName":
            obj.get("scientific_name", ""),

        "OldEnglishName":
            obj.get("old_english_name", ""),

        "NewEnglishName":
            obj.get("new_english_name", ""),

        "Status":
            decision.get("status", ""),

        "Action":
            decision.get("action", ""),

        "Reason":
            decision.get("reason", ""),

        "ClosingSummary":
            decision.get("closing_summary", ""),

        "DecisionDate":
            decision.get("decision_date", ""),

        "ProposalType":
            proposal.get("proposal_type", ""),

        "TargetTaxonomy":
            ", ".join(proposal.get("target_taxonomy", [])),

        "Avilist":
            authorities.get("Avilist", ""),

        "Clements":
            authorities.get("Clements", ""),

        "BirdLife":
            authorities.get("BirdLife", ""),

        "IOC":
            authorities.get("IOC", ""),

        "Vote":
            vote.get("summary", ""),

        "VotesFor":
            vote.get("for", ""),

        "VotesAgainst":
            vote.get("against", ""),

        "Abstain":
            vote.get("abstain", ""),

        "NotVoted":
            vote.get("not_voted", ""),

        "VoteSource":
            vote.get("source", ""),

        "ForVoters":
            ", ".join(voters.get("for", [])),

        "AgainstVoters":
            ", ".join(voters.get("against", [])),

        "AbstainVoters":
            ", ".join(voters.get("abstain", [])),

        "NotVotedVoters":
            ", ".join(voters.get("not_voted", [])),

        "ImplementationAuthority":
            implementation.get("authority", ""),

        "ImplementationVersion":
            implementation.get("version", ""),

        "ImplementedName":
            implementation.get("implemented_name", ""),

        "ImplementationNotes":
            implementation.get("notes", ""),

        "GitHubIssue":
            github.get("issue_number", ""),

        "GitHubTitle":
            github.get("issue_title", ""),

        "GitHubURL":
            github.get("issue_url", ""),

        "GitHubLabels":
            ", ".join(github.get("labels", [])),

        "GitHubClosedBy":
            github.get("closed_by", ""),

        "GitHubCreated":
            github.get("created_at", ""),

        "GitHubClosed":
            github.get("closed_at", "")
    }


def main():

    rows = []

    json_files = sorted(INPUT_DIR.glob("*.json"))

    if not json_files:
        print("No JSON files found.")
        return

    for json_file in json_files:

        print(f"Reading {json_file.name}")

        with open(json_file, encoding="utf-8") as f:
            data = json.load(f)
        
#        obj = data.get("decisions", [])
#        print(f"Reading decisions {obj}")
        
        for obj in data.get("decisions", []):
#            print(f"Reading decisions {obj}")
            row = csv_row(obj)
            row["SourceFile"] = json_file.name
            rows.append(row)

    rows.sort(
        key=lambda r: (
            r["ScientificName"],
            r["GitHubIssue"]
        )
    )

    with open(
        OUTPUT_CSV,
        "w",
        newline="",
        encoding="utf-8"
    ) as f:

        writer = csv.DictWriter(
            f,
            fieldnames=FIELDNAMES,
            extrasaction="ignore"
        )

        writer.writeheader()
        writer.writerows(rows)

    print()
    print(f"Processed {len(json_files)} JSON files.")
    print(f"Wrote {len(rows)} taxa.")
    print(f"Saved {OUTPUT_CSV}")


if __name__ == "__main__":
    main()