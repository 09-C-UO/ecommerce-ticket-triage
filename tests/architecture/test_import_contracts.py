from importlinter.cli import lint_imports


def test_architecture_contracts_are_kept() -> None:
    assert lint_imports() == 0
