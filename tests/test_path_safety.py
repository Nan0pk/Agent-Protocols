"""path_safety must fail closed on traversal, symlinks and non-regular files."""

from __future__ import annotations

import os
from pathlib import Path

import pytest
from path_safety import (
    is_regular_file,
    is_strictly_under,
    prove_containment,
    safe_copy,
    safe_copy_tree,
    safe_segment,
)


@pytest.mark.parametrize("bad", ["", ".", "..", "-rf", "a/b", "a\\b", "a\0b", "a b", "x$"])
def test_unsafe_segments_are_rejected(bad: str) -> None:
    assert not safe_segment(bad)


def test_safe_segment_accepts_ordinary_names() -> None:
    assert safe_segment("report-2026.12.05+v1:final_A")


def test_traversal_is_not_contained(tmp_path: Path) -> None:
    run = tmp_path / "run"
    run.mkdir()
    (tmp_path / "secret").write_text("x", encoding="utf-8")
    assert not is_strictly_under(run / ".." / "secret", run)
    with pytest.raises(ValueError, match="containment proof failed"):
        prove_containment(run / ".." / "secret", run)


def test_symlink_escape_is_not_contained(tmp_path: Path) -> None:
    run = tmp_path / "run"
    run.mkdir()
    outside = tmp_path / "outside.txt"
    outside.write_text("x", encoding="utf-8")
    (run / "link").symlink_to(outside)
    assert not is_strictly_under(run / "link", run)
    assert not is_regular_file(run / "link")


def test_safe_copy_refuses_symlink_source_and_destination(tmp_path: Path) -> None:
    real = tmp_path / "real.txt"
    real.write_text("data", encoding="utf-8")
    link = tmp_path / "link.txt"
    link.symlink_to(real)
    with pytest.raises(ValueError, match="non-regular file or symlink"):
        safe_copy(link, tmp_path / "out.txt")
    with pytest.raises(ValueError, match="through symlink"):
        safe_copy(real, link)


def test_safe_copy_tree_refuses_a_tree_with_a_symlink(tmp_path: Path) -> None:
    src = tmp_path / "src"
    (src / "sub").mkdir(parents=True)
    (src / "sub" / "a.txt").write_text("a", encoding="utf-8")
    (src / "escape").symlink_to("/etc")
    with pytest.raises(ValueError, match="non-regular/symlink"):
        safe_copy_tree(src, tmp_path / "dst")
    assert not (tmp_path / "dst" / "sub" / "a.txt").exists(), "nothing is copied from a hostile tree"


def test_safe_copy_tree_copies_a_clean_tree(tmp_path: Path) -> None:
    src = tmp_path / "src"
    (src / "sub").mkdir(parents=True)
    (src / "sub" / "a.txt").write_text("a", encoding="utf-8")
    copied = safe_copy_tree(src, tmp_path / "dst")
    assert [p.relative_to(tmp_path / "dst").as_posix() for p in copied] == ["sub/a.txt"]


@pytest.mark.skipif(not hasattr(os, "mkfifo"), reason="needs FIFOs")
def test_fifo_is_not_a_regular_file(tmp_path: Path) -> None:
    fifo = tmp_path / "pipe"
    os.mkfifo(fifo)
    assert not is_regular_file(fifo)
