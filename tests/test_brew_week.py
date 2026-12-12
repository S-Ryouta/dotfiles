import hashlib
import runpy
import unittest
from pathlib import Path
from unittest.mock import patch

main = runpy.run_path(str(Path(__file__).resolve().parents[1] / "scripts/brew-week.py"))["main"]
module = main.__globals__


def formula(deps):
    return dict(tap="homebrew/core", deprecated=False, disabled=False, dependencies=deps,
                versions={"stable": "1"}, ruby_source_path="Formula/x/x.rb",
                ruby_source_checksum={"sha256": hashlib.sha256(b"old").hexdigest()},
                bottle={"stable": {"files": {"all": {"sha256": "a"*64}}}})


class Policy(unittest.TestCase):
    def test_hold(self):
        item = formula([])
        with patch.dict(module, fetch=lambda _: b"new"):
            self.assertEqual(module["check"](item, {"core": "ref"}), "changed or new")
        item["disabled"] = True
        self.assertEqual(module["check"](item, {}), "unsupported")

    def test_install(self):
        for changed in [True, False]:
            data = {"eza": formula(["dep"]), "dep": formula([])}
            if changed:
                data["dep"]["ruby_source_checksum"]["sha256"] = "0"*64
            with patch.dict(module, snapshot=lambda _: "ref", fetch=lambda _: b"old",
                            info=lambda names: {n: data[n] for n in names}), \
                    patch("sys.argv", ["script", "--install", "eza"]), \
                    patch("subprocess.run") as install:
                if changed:
                    with self.assertRaisesRegex(SystemExit, "Install held: dep"):
                        main()
                    install.assert_not_called()
                else:
                    main()
                    install.assert_called_once()


if __name__ == "__main__":
    unittest.main()
