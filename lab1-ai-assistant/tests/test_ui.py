#!/usr/bin/env python3
"""
UI Tests for VIT AI Assistant
BACSE205 Assessment 1
REG_NO: 25BCE2461
"""

REG_NO = "25BCE2461"

def print_test_header(name: str):
    print(f"\n{'='*70}")
    print(f"REG_NO: {REG_NO}")
    print(f"TEST: {name}")
    print(f"{'='*70}")

def test_styles_import():
    print_test_header("UI - Styles Import")
    from ai_assistant.ui.styles import console, print_header, print_section, print_subsection
    print("  PASSED")

def test_app_import():
    print_test_header("UI - App Import")
    from ai_assistant.ui.app import main_menu, run_rule_change_demo
    print("  PASSED")

def test_rich_theme():
    print_test_header("UI - Rich Theme")
    from ai_assistant.ui.styles import custom_theme
    assert "header" in custom_theme.styles
    assert "subsection" in custom_theme.styles
    print("  PASSED")

def run_all():
    print(f"\n{'#'*70}")
    print(f"REG_NO: {REG_NO}")
    print(f"UI TESTS")
    print(f"{'#'*70}")

    tests = [
        test_styles_import,
        test_app_import,
        test_rich_theme,
    ]

    passed = failed = 0
    for t in tests:
        try:
            t()
            passed += 1
        except Exception as e:
            failed += 1
            print(f"  FAILED: {e}")

    print(f"\n{'='*70}")
    print(f"REG_NO: {REG_NO}")
    print(f"UI TEST SUMMARY: {passed} passed, {failed} failed")
    print(f"{'='*70}")
    if failed:
        sys.exit(1)

if __name__ == "__main__":
    run_all()