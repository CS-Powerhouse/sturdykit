from __future__ import annotations

from pathlib import Path

from sturdykit.git_checkout import GitCheckout, head_commit

MAIN_SHA = "a" * 40
FEATURE_SHA = "b" * 40
PACKED_SHA = "c" * 40


def _repository(root: Path, head: str = "ref: refs/heads/main") -> Path:
    git = root / ".git"
    (git / "refs" / "heads").mkdir(parents=True)
    (git / "HEAD").write_text(head + "\n", encoding="utf-8")
    (git / "refs" / "heads" / "main").write_text(MAIN_SHA + "\n", encoding="utf-8")
    (git / "packed-refs").write_text(
        "# pack-refs with: peeled fully-peeled sorted\n"
        f"{PACKED_SHA} refs/remotes/origin/main\n",
        encoding="utf-8",
    )
    return git


def test_a_branch_and_its_commit_come_off_disk(tmp_path: Path) -> None:
    _repository(tmp_path)
    checkout = GitCheckout(tmp_path)
    assert checkout.branch == "main"
    assert checkout.head_commit == MAIN_SHA
    assert head_commit(tmp_path) == MAIN_SHA


def test_a_packed_ref_is_found(tmp_path: Path) -> None:
    _repository(tmp_path)
    assert GitCheckout(tmp_path).commit_of("refs/remotes/origin/main") == PACKED_SHA


def test_a_detached_head_has_a_commit_and_no_branch(tmp_path: Path) -> None:
    _repository(tmp_path, head=FEATURE_SHA)
    checkout = GitCheckout(tmp_path)
    assert checkout.branch is None
    assert checkout.head_commit == FEATURE_SHA


def test_a_linked_worktree_reads_its_own_head_and_the_shared_refs(tmp_path: Path) -> None:
    main_git = _repository(tmp_path / "repo")
    (main_git / "refs" / "heads" / "feature").write_text(FEATURE_SHA, encoding="utf-8")
    worktree_git = main_git / "worktrees" / "feature"
    worktree_git.mkdir(parents=True)
    (worktree_git / "HEAD").write_text("ref: refs/heads/feature\n", encoding="utf-8")
    (worktree_git / "commondir").write_text("../..\n", encoding="utf-8")
    tree = tmp_path / "tree"
    tree.mkdir()
    (tree / ".git").write_text(f"gitdir: {worktree_git}\n", encoding="utf-8")

    checkout = GitCheckout(tree)
    assert checkout.branch == "feature"
    assert checkout.head_commit == FEATURE_SHA


def test_a_relative_gitdir_is_anchored_to_the_file_not_the_working_directory(tmp_path: Path) -> None:
    main_git = _repository(tmp_path / "repo")
    tree = tmp_path / "repo" / "wt"
    tree.mkdir()
    (tree / ".git").write_text("gitdir: ../.git\n", encoding="utf-8")
    assert GitCheckout(tree).git_dir == tree / ".." / ".git"
    assert GitCheckout(tree).head_commit == MAIN_SHA
    assert main_git.is_dir()


def test_a_folder_that_is_not_a_checkout_answers_none(tmp_path: Path) -> None:
    checkout = GitCheckout(tmp_path)
    assert checkout.git_dir is None
    assert checkout.branch is None
    assert checkout.head_commit is None
    assert checkout.commit_of("refs/heads/main") is None


def test_an_absent_ref_answers_none(tmp_path: Path) -> None:
    _repository(tmp_path)
    assert GitCheckout(tmp_path).commit_of("refs/heads/nowhere") is None
