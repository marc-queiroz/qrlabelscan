"""Typer CLI entrypoint."""

from __future__ import annotations

import logging
from datetime import datetime
from pathlib import Path
from typing import Annotated

import typer

from qrlabelscan import __version__
from qrlabelscan.image_io import ImageDiscoveryError, discover_images
from qrlabelscan.models import ScanConfig
from qrlabelscan.report import build_output_path, write_report
from qrlabelscan.scanner import QRScanner

app = typer.Typer(help="Scan images, decode QR codes, and write timestamped reports.")

LOGGER = logging.getLogger("qrlabelscan")


def _configure_logging(verbose: bool, debug: bool) -> None:
    level = logging.DEBUG if debug else logging.INFO if verbose else logging.WARNING
    logging.basicConfig(
        level=level,
        format="%(asctime)s %(levelname)s %(name)s: %(message)s",
    )


@app.callback(invoke_without_command=False)
def main(
    version: Annotated[
        bool,
        typer.Option(
            "--version",
            help="Show version and exit.",
            is_eager=True,
        ),
    ] = False,
) -> None:
    if version:
        typer.echo(f"qrlabelscan {__version__}")
        raise typer.Exit(code=0)


@app.command()
def scan(
    inputs: Annotated[
        list[Path],
        typer.Argument(help="Input image files and/or directories."),
    ],
    output_dir: Annotated[
        Path,
        typer.Option("--output-dir", help="Directory where output report will be written."),
    ] = Path("."),
    recursive: Annotated[
        bool,
        typer.Option("--recursive", help="Recursively scan directories for images."),
    ] = False,
    debug: Annotated[
        bool,
        typer.Option("--debug", help="Enable debug logs and save debug artifacts."),
    ] = False,
    verbose: Annotated[
        bool,
        typer.Option("--verbose", help="Enable verbose logs."),
    ] = False,
    save_debug_tiles: Annotated[
        bool,
        typer.Option(
            "--save-debug-tiles", help="Save tile images that produced detections (debug mode)."
        ),
    ] = False,
) -> None:
    """Scan provided images for QR codes."""
    _configure_logging(verbose=verbose, debug=debug)

    if not inputs:
        typer.echo("No input paths provided.", err=True)
        raise typer.Exit(code=2)

    try:
        image_paths = discover_images(inputs, recursive=recursive)
    except ImageDiscoveryError as exc:
        typer.echo(str(exc), err=True)
        raise typer.Exit(code=2) from exc

    if not image_paths:
        typer.echo("No supported images found in the provided inputs.", err=True)
        raise typer.Exit(code=2)

    now = datetime.now()
    output_path = build_output_path(output_dir=output_dir, now=now)
    debug_root = output_dir / "debug-artifacts" / now.strftime("%Y%m%d-%H%M%S")

    scanner = QRScanner(
        ScanConfig(
            debug=debug,
            save_detected_tiles=save_debug_tiles,
        )
    )

    results = scanner.scan_images(image_paths, debug_root=debug_root if debug else None)

    report_path = write_report(results, output_path)
    typer.echo(f"Wrote report: {report_path}")

    failures = sum(1 for result in results if result.errors)
    for result in results:
        if result.errors:
            for err in result.errors:
                LOGGER.error("%s: %s", result.image_path, err)
        elif verbose or debug:
            LOGGER.info("%s: %d QR code(s)", result.image_path, len(result.detections))

    if failures:
        raise typer.Exit(code=1)
