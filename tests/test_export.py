import os, sys, tempfile
sys.path.insert(0, "src")
from cli import Session

def main():
    sess = Session()
    assert "Series created" in sess.cmd("series Cloud9 | Rivals | 3")
    sess.cmd("newgame")
    with tempfile.TemporaryDirectory() as d:
        path = os.path.join(d, "prep.md")
        out = sess.cmd(f"export {path}")
        assert "exported" in out, out
        text = open(path, encoding="utf-8").read()
        assert "Cloud9" in text and "Rivals" in text, text[:200]
        assert text.endswith("\n")
    print("test_export PASS")

if __name__ == "__main__":
    main()
