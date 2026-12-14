"""UI module tests for VIT AI Assistant."""

from ai_assistant.core.models import REG_NO
from ai_assistant.ui import app, styles


def test_styles_exports():
    assert styles.console is not None
    assert callable(styles.print_header)
    assert callable(styles.print_section)
    assert callable(styles.print_subsection)
    assert callable(styles.print_table)


def test_app_exports():
    assert callable(app.main_menu)
    assert callable(app.run_rule_change_demo)
    assert len(app.MENU_CHOICES) == 5


def test_rich_theme_and_reg_no():
    assert "header" in styles.custom_theme.styles
    assert "subsection" in styles.custom_theme.styles
    assert REG_NO == "25BCE2461"
