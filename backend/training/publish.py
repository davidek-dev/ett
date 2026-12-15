"""Upload trained artefacts to a Hugging Face model repository.

Usage (from ``backend/``, with a write token in HF_TOKEN):

    uv run python -m training.publish --repo davidek-dev/ett-models --dir ../storage/artefacts \
        --reports ../storage/reports

The deployment pulls the artefacts from this repository, pinned to a revision.
"""

from __future__ import annotations

import argparse
from pathlib import Path

from huggingface_hub import HfApi


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description="Publish model artefacts to the Hugging Face Hub")
    parser.add_argument("--repo", required=True, help="e.g. davidek-dev/ett-models")
    parser.add_argument("--dir", type=Path, default=Path("../storage/artefacts"))
    parser.add_argument("--reports", type=Path, help="optional directory with HTML data reports")
    parser.add_argument("--message", default="Update model artefacts")
    parser.add_argument("--private", action="store_true")
    args = parser.parse_args(argv)

    if not any(args.dir.glob("*/manifest.json")):
        raise SystemExit(f"No trained routes in {args.dir.resolve()}. Run training.train first.")

    api = HfApi()
    api.create_repo(args.repo, repo_type="model", private=args.private, exist_ok=True)
    commit = api.upload_folder(
        repo_id=args.repo,
        repo_type="model",
        folder_path=str(args.dir),
        commit_message=args.message,
        allow_patterns=["*/manifest.json", "*/*.joblib", "*/*.ubj", "summary_*.json", "README.md"],
    )
    if args.reports and any(args.reports.glob("*.html")):
        commit = api.upload_folder(
            repo_id=args.repo,
            repo_type="model",
            folder_path=str(args.reports),
            path_in_repo="reports",
            commit_message=f"{args.message} (reports)",
            allow_patterns=["*.html"],
        )
    print(f"Uploaded to https://huggingface.co/{args.repo}")
    print(f"Commit: {commit.oid}  (set HF_MODEL_REVISION to this value to pin the deployment)")


if __name__ == "__main__":
    main()
