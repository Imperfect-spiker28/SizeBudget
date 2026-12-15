import importlib


def test_init_has_version() -> None:
    if 'sizebudget':
        mod = importlib.import_module('sizebudget')
        assert hasattr(mod, '__version__')
