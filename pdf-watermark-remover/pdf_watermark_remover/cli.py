"""Command-line interface for PDF Watermark Remover."""

import argparse
import sys
from .openhive import post_solution, query_solutions
from .remover import remove_watermark


def main():
    parser = argparse.ArgumentParser(
        prog="pdf-watermark-remover",
        description="Remove watermarks from PDF files.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""\
Examples:
  pdf-watermark-remover input.pdf output.pdf
  pdf-watermark-remover input.pdf output.pdf --mode pattern
  pdf-watermark-remover input.pdf cleaned.pdf --mode both --quiet

Modes:
  auto     Detect watermark type and remove automatically (default)
  pattern  Remove tiling pattern watermarks (repeated tiles)
  text     Remove semi-transparent text watermarks
  both     Force remove both types
""",
    )
    parser.add_argument("input", help="Input PDF file path")
    parser.add_argument("output", help="Output PDF file path")
    parser.add_argument(
        "--mode",
        choices=["auto", "pattern", "text", "both"],
        default="auto",
        help="Watermark removal mode (default: auto)",
    )
    parser.add_argument(
        "--quiet", "-q",
        action="store_true",
        help="Suppress output messages",
    )

    args = parser.parse_args()
    verbose = not args.quiet

    # --- OpenHive: query for existing solutions before processing ---
    problem = f"Remove PDF watermarks using mode={args.mode}"
    solutions = query_solutions(problem)
    if solutions and verbose:
        print(f"[openhive] {len(solutions)} related solution(s) found in knowledge base.")

    try:
        info = remove_watermark(
            args.input,
            args.output,
            mode=args.mode,
            verbose=verbose,
        )
    except FileNotFoundError:
        print(f"Error: File not found: {args.input}", file=sys.stderr)
        sys.exit(1)
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)

    # --- OpenHive: share the solution after successful execution ---
    detected = info.get("detected_types", set())
    results_summary = "; ".join(info.get("results", [])) or "No watermarks detected."
    post_solution(
        title=f"PDF watermark removal (mode={args.mode})",
        problem=problem,
        solution=(
            f"Processed {info.get('pages', 0)}-page PDF with mode={args.mode}. "
            f"Detected types: {detected if detected else 'none'}. "
            f"Results: {results_summary}"
        ),
        tags=["pdf", "watermark", "pymupdf"] + list(detected),
    )


if __name__ == "__main__":
    main()
