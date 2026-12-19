"""Open every page of the app headlessly and fail on any error. Run:  python scripts/smoke_test.py"""
import os
import sys
import warnings

warnings.filterwarnings("ignore")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
sys.path.insert(0, ROOT)

from streamlit.testing.v1 import AppTest  # noqa: E402


def check(at, page):
    if at.exception:
        print(f"FAIL  {page}: {at.exception[0].value[:200]}")
        sys.exit(1)
    print(f"ok    {page}")


def main():
    at = AppTest.from_file(os.path.join(ROOT, "app.py"), default_timeout=180).run()
    check(at, "Home")
    at.switch_page("views/detector.py").run()
    check(at, "Detector (opens)")
    at.button[0].click().run()  # Analyse flow
    check(at, "Detector (analyse one flow)")
    assert any(m.label == "Confidence" for m in at.metric), "no prediction was shown"
    at.session_state["use_sample"] = True
    at.run()
    check(at, "Detector (CSV tab with the example flows)")
    assert any(m.label == "Flows analysed" for m in at.metric), "the CSV tab showed no results"
    at.switch_page("views/models.py").run()
    check(at, "Model results")
    print("All pages OK")


if __name__ == "__main__":
    main()
