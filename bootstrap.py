"""
Shared setup for every Streamlit page. Lives at project root (not in pages/)
so Streamlit's auto-nav ignores it.
"""

import sys
from pathlib import Path

import streamlit as st

_ROOT = Path(__file__).parent

# Product identifier — change per BMT product when reusing this file.
PRODUCT_NAME = "BMT Job Cost Tracker"
COMPANY_NAME = "Black Mountain Technologies Inc."


def bootstrap():
    """Inject theme, ensure project root is on sys.path, render sidebar brand."""
    if str(_ROOT) not in sys.path:
        sys.path.insert(0, str(_ROOT))

    css_path = _ROOT / "styles" / "theme.css"
    if css_path.exists():
        st.markdown(f"<style>{css_path.read_text()}</style>", unsafe_allow_html=True)

    _brand_block()


def _brand_block():
    """Sidebar header: product identifier + company name. Renders on every page."""
    st.sidebar.markdown(
        f"""
        <div class="bmt-brand">
            <div class="bmt-brand-product">{PRODUCT_NAME}</div>
            <div class="bmt-brand-company">{COMPANY_NAME}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )
