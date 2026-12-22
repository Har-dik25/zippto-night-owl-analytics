"""Run with python test_app.py from the project root."""
from streamlit.testing.v1 import AppTest

app = AppTest.from_file("app.py", default_timeout=90).run()


def verify(*values):
    assert not app.exception, app.exception
    assert len(app.get("plotly_chart")) == 7
    panels = [element.proto.body for element in app.get("html")]
    overview = "".join(panels[:2])
    assert all(v in overview for v in values), overview
    # Experiment, forecast and full-period audit ignore operational filters.
    for invariant in ("+14.855%", "−₹12.48", "14,280", "316,981"):
        assert invariant in "".join(panels[2:]), invariant
    print("Passed", *values)


verify("29,343", "−₹21.52", "85.72%", "80.31%", "−₹631,513.43", "₹475.08", "8,968")
assert "48 whole orders" in "".join(x.proto.body for x in app.get("html"))
app.sidebar.selectbox[0].select("Hyderabad").run()
verify("5,061", "−₹52.14", "−₹263,896.17")
app.sidebar.selectbox[0].select("All")
app.sidebar.selectbox[1].select("Day").run()
verify("144,383", "₹97.17", "66.58%")
app.sidebar.selectbox[1].select("All").run()
verify("173,726","₹13,398,800.33")
app.sidebar.selectbox[1].select("Night")
app.sidebar.selectbox[2].select("Free")
app.slider[0].set_range(1,1).run()
verify("2,287","−₹29.14")
app.chat_input[0].set_value("margin by store").run()
assert not app.exception and len(app.chat_message) == 2
app.sidebar.selectbox[3].select("SBEN01").run()
assert not app.exception and "SBEN01" in app.get("html")[0].proto.body
app.sidebar.selectbox[0].select("Mumbai").run()
assert app.sidebar.selectbox[3].value=="All"
app.sidebar.button[0].click().run()
verify("29,343","−₹21.52")
for key in ("Band","Hour","Group","City"):
    app.radio[0].set_value(key).run()
    assert not app.exception
for metric in ("Total CM","Orders","Refund %"):
    app.selectbox[0].select(metric).run()
    assert not app.exception
print("Filter reset, comparisons, single-store, chat and full-cohort checks passed.")
