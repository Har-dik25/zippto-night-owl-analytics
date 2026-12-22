from streamlit.testing.v1 import AppTest
app=AppTest.from_file("app.py",default_timeout=90).run()
def verify(*values):
    assert not app.exception, app.exception
    actual=[m.value for m in app.metric]
    print(actual)
    assert all(v in actual for v in values)
verify("29,343","₹-21.52","85.72%","80.31%")
app.sidebar.selectbox[0].select("Hyderabad").run()
verify("5,061","₹-52.14")
app.sidebar.selectbox[0].select("All")
app.sidebar.selectbox[1].select("Day").run()
verify("144,383","₹97.17")
app.sidebar.selectbox[1].select("Night")
app.sidebar.selectbox[2].select("Free")
app.slider[0].set_range(1,1).run()
verify("2,287")
app.chat_input[0].set_value("margin by store").run()
assert not app.exception and len(app.chat_message)==2
