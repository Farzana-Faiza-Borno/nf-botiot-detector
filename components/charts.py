"""Small Altair charts shared by the detector tabs."""
import altair as alt
import streamlit as st

import ui


def _colors():
    return alt.Scale(domain=list(ui.COLORS), range=list(ui.COLORS.values()))


def prob_chart(series):
    """Horizontal bars: the probability a model gives each class."""
    d = series.rename("probability").rename_axis("class").reset_index()
    chart = alt.Chart(d).mark_bar(cornerRadiusEnd=4).encode(
        x=alt.X("probability:Q", scale=alt.Scale(domain=[0, 1]), axis=alt.Axis(format="%", title=None)),
        y=alt.Y("class:N", sort="-x", title=None),
        color=alt.Color("class:N", legend=None, scale=_colors()),
        tooltip=["class", alt.Tooltip("probability:Q", format=".1%")],
    ).properties(height=40 * len(d) + 20, width="container")
    st.altair_chart(chart, width="stretch")


def count_chart(counts, classes):
    """Horizontal bars: how many flows were predicted as each class."""
    d = counts.rename("flows").rename_axis("class").reset_index()
    chart = alt.Chart(d).mark_bar(cornerRadiusEnd=4).encode(
        x=alt.X("flows:Q", title="Number of flows", axis=alt.Axis(tickMinStep=1)),
        y=alt.Y("class:N", sort=classes, title=None),
        color=alt.Color("class:N", legend=None, scale=_colors()),
        tooltip=["class", "flows"],
    ).properties(height=40 * len(d) + 20, width="container")
    st.altair_chart(chart, width="stretch")
