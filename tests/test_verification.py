from toneshift.verification import verify_email

def test_date_and_duration_preserved():
    facts={"duration":"3 أيام","start_date":"15 ديسمبر","recipient":"مدير الموارد البشرية"}
    text="سعادة مدير الموارد البشرية المحترم\\nالسلام عليكم\\nالموضوع: طلب إجازة\\nإجازة لمدة ثلاثة أيام تبدأ في 15 ديسمبر.\\nمع خالص التقدير"
    assert verify_email(facts,text)["passed"]

def test_missing_date_fails():
    facts={"duration":"3 أيام","start_date":"15 ديسمبر","recipient":"مدير الموارد البشرية"}
    text="سعادة مدير الموارد البشرية\\nالموضوع: طلب إجازة\\nإجازة لمدة ثلاثة أيام.\\nمع التقدير"
    assert not verify_email(facts,text)["passed"]
