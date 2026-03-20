#!/usr/bin/env python3
"""
NotebookLM Skill — powered by notebooklm-py (by Teng Lin)
Automates notebook creation, YouTube source ingestion, and deliverable generation.
"""

import argparse
import asyncio
import json
import sys
from pathlib import Path


async def create_notebook(name: str) -> dict:
    from notebooklm import NotebookLMClient

    async with await NotebookLMClient.from_storage() as client:
        nb = await client.notebooks.create(name)
        result = {"id": nb.id, "name": getattr(nb, "title", name), "status": "created"}
        print(json.dumps(result, indent=2))
        return result


async def add_sources(notebook_id: str, urls: list[str]) -> dict:
    from notebooklm import NotebookLMClient

    results = []
    async with await NotebookLMClient.from_storage() as client:
        for url in urls:
            try:
                print(f"  Adding: {url}", file=sys.stderr)
                await client.sources.add_url(notebook_id, url, wait=True)
                results.append({"url": url, "status": "added"})
            except Exception as e:
                results.append({"url": url, "status": "error", "error": str(e)})

    output = {"notebook_id": notebook_id, "sources": results, "total": len(urls),
              "success": sum(1 for r in results if r["status"] == "added")}
    print(json.dumps(output, indent=2))
    return output


async def ask_question(notebook_id: str, question: str) -> dict:
    from notebooklm import NotebookLMClient

    async with await NotebookLMClient.from_storage() as client:
        result = await client.chat.ask(notebook_id, question)
        output = {"notebook_id": notebook_id, "question": question, "answer": result.answer}
        print(json.dumps(output, indent=2))
        return output


async def generate_artifact(notebook_id: str, artifact_type: str, output_path: str | None,
                             style: str | None = None) -> dict:
    from notebooklm import NotebookLMClient

    valid_types = ["infographic", "slide_deck", "flashcards", "audio", "mind_map"]
    if artifact_type not in valid_types:
        print(json.dumps({"error": f"Unknown artifact type '{artifact_type}'. Valid: {valid_types}"}))
        sys.exit(1)

    async with await NotebookLMClient.from_storage() as client:
        print(f"Generating {artifact_type} for notebook {notebook_id}...", file=sys.stderr)

        if artifact_type == "infographic":
            status = await client.artifacts.generate_infographic(notebook_id)
            await client.artifacts.wait_for_completion(notebook_id, status.task_id)
            if output_path:
                await client.artifacts.download_infographic(notebook_id, output_path)

        elif artifact_type == "slide_deck":
            status = await client.artifacts.generate_slide_deck(notebook_id)
            await client.artifacts.wait_for_completion(notebook_id, status.task_id)
            if output_path:
                await client.artifacts.download_slide_deck(notebook_id, output_path)

        elif artifact_type == "flashcards":
            status = await client.artifacts.generate_flashcards(notebook_id)
            await client.artifacts.wait_for_completion(notebook_id, status.task_id)
            if output_path:
                await client.artifacts.download_flashcards(notebook_id, output_path,
                                                            output_format="json")

        elif artifact_type == "audio":
            fmt = style or "deep-dive"
            status = await client.artifacts.generate_audio_overview(notebook_id, format=fmt)
            await client.artifacts.wait_for_completion(notebook_id, status.task_id)
            if output_path:
                await client.artifacts.download_audio(notebook_id, output_path)

        elif artifact_type == "mind_map":
            status = await client.artifacts.generate_mind_map(notebook_id)
            await client.artifacts.wait_for_completion(notebook_id, status.task_id)
            if output_path:
                await client.artifacts.download_mind_map(notebook_id, output_path)

        result = {
            "notebook_id": notebook_id,
            "artifact_type": artifact_type,
            "status": "completed",
            "output_path": output_path,
        }
        print(json.dumps(result, indent=2))
        return result


async def full_pipeline(notebook_name: str, urls: list[str], question: str | None,
                         artifacts: list[str], output_dir: str) -> dict:
    """Create notebook, add sources, ask question, generate all requested artifacts."""
    from notebooklm import NotebookLMClient

    Path(output_dir).mkdir(parents=True, exist_ok=True)
    summary = {}

    async with await NotebookLMClient.from_storage() as client:
        # 1. Create notebook
        print(f"\n[1/4] Creating notebook: {notebook_name}", file=sys.stderr)
        nb = await client.notebooks.create(notebook_name)
        notebook_id = nb.id
        summary["notebook_id"] = notebook_id
        summary["notebook_name"] = notebook_name

        # 2. Add all YouTube sources
        print(f"\n[2/4] Adding {len(urls)} YouTube sources...", file=sys.stderr)
        source_results = []
        for i, url in enumerate(urls, 1):
            print(f"  [{i}/{len(urls)}] {url}", file=sys.stderr)
            try:
                await client.sources.add_url(notebook_id, url, wait=True)
                source_results.append({"url": url, "status": "added"})
            except Exception as e:
                source_results.append({"url": url, "status": "error", "error": str(e)})
        summary["sources"] = source_results

        # 3. Ask analysis question
        if question:
            print(f"\n[3/4] Requesting analysis: {question[:80]}...", file=sys.stderr)
            chat_result = await client.chat.ask(notebook_id, question)
            summary["analysis"] = chat_result.answer
        else:
            summary["analysis"] = None

        # 4. Generate artifacts
        print(f"\n[4/4] Generating artifacts: {artifacts}", file=sys.stderr)
        artifact_results = []
        for artifact_type in artifacts:
            try:
                ext_map = {
                    "infographic": "png",
                    "slide_deck": "pdf",
                    "flashcards": "json",
                    "audio": "mp3",
                    "mind_map": "json",
                }
                ext = ext_map.get(artifact_type, "bin")
                out_path = str(Path(output_dir) / f"{artifact_type}.{ext}")

                if artifact_type == "infographic":
                    status = await client.artifacts.generate_infographic(notebook_id)
                    await client.artifacts.wait_for_completion(notebook_id, status.task_id)
                    await client.artifacts.download_infographic(notebook_id, out_path)
                elif artifact_type == "slide_deck":
                    status = await client.artifacts.generate_slide_deck(notebook_id)
                    await client.artifacts.wait_for_completion(notebook_id, status.task_id)
                    await client.artifacts.download_slide_deck(notebook_id, out_path)
                elif artifact_type == "flashcards":
                    status = await client.artifacts.generate_flashcards(notebook_id)
                    await client.artifacts.wait_for_completion(notebook_id, status.task_id)
                    await client.artifacts.download_flashcards(notebook_id, out_path, output_format="json")
                elif artifact_type == "audio":
                    status = await client.artifacts.generate_audio_overview(notebook_id)
                    await client.artifacts.wait_for_completion(notebook_id, status.task_id)
                    await client.artifacts.download_audio(notebook_id, out_path)
                elif artifact_type == "mind_map":
                    status = await client.artifacts.generate_mind_map(notebook_id)
                    await client.artifacts.wait_for_completion(notebook_id, status.task_id)
                    await client.artifacts.download_mind_map(notebook_id, out_path)

                artifact_results.append({"type": artifact_type, "status": "completed", "path": out_path})
            except Exception as e:
                artifact_results.append({"type": artifact_type, "status": "error", "error": str(e)})

        summary["artifacts"] = artifact_results

    print(json.dumps(summary, indent=2))
    return summary


def main():
    parser = argparse.ArgumentParser(description="NotebookLM automation skill")
    subparsers = parser.add_subparsers(dest="command", required=True)

    # create-notebook
    p_create = subparsers.add_parser("create-notebook", help="Create a new notebook")
    p_create.add_argument("name", help="Notebook name")

    # add-sources
    p_sources = subparsers.add_parser("add-sources", help="Add YouTube URLs to a notebook")
    p_sources.add_argument("notebook_id", help="Notebook ID")
    p_sources.add_argument("urls", nargs="+", help="YouTube URLs to add")

    # ask
    p_ask = subparsers.add_parser("ask", help="Ask a question / request analysis")
    p_ask.add_argument("notebook_id", help="Notebook ID")
    p_ask.add_argument("question", help="Question to ask")

    # generate
    p_gen = subparsers.add_parser("generate", help="Generate a deliverable artifact")
    p_gen.add_argument("notebook_id", help="Notebook ID")
    p_gen.add_argument("artifact_type",
                       choices=["infographic", "slide_deck", "flashcards", "audio", "mind_map"],
                       help="Type of artifact to generate")
    p_gen.add_argument("--output", "-o", default=None, help="Output file path")
    p_gen.add_argument("--style", default=None, help="Style hint (e.g. for audio: deep-dive, brief)")

    # pipeline (full end-to-end)
    p_pipe = subparsers.add_parser("pipeline", help="Full pipeline: create notebook, add URLs, analyze, generate")
    p_pipe.add_argument("name", help="Notebook name")
    p_pipe.add_argument("--urls", nargs="+", required=True, help="YouTube URLs")
    p_pipe.add_argument("--question", default=None, help="Analysis question to ask")
    p_pipe.add_argument("--artifacts", nargs="+",
                        choices=["infographic", "slide_deck", "flashcards", "audio", "mind_map"],
                        default=["infographic"],
                        help="Artifacts to generate (default: infographic)")
    p_pipe.add_argument("--output-dir", default="./notebooklm_output", help="Output directory")

    args = parser.parse_args()

    if args.command == "create-notebook":
        asyncio.run(create_notebook(args.name))
    elif args.command == "add-sources":
        asyncio.run(add_sources(args.notebook_id, args.urls))
    elif args.command == "ask":
        asyncio.run(ask_question(args.notebook_id, args.question))
    elif args.command == "generate":
        asyncio.run(generate_artifact(args.notebook_id, args.artifact_type, args.output, args.style))
    elif args.command == "pipeline":
        asyncio.run(full_pipeline(args.name, args.urls, args.question, args.artifacts, args.output_dir))


if __name__ == "__main__":
    main()
