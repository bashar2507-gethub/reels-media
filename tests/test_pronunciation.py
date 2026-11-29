from app.pronunciation import problems, voice_texts


def test_clean_text_passes():
    assert problems("[quickly] زِد الوزن إذا كمّلت الاثنعش بسهولة، و Blanket يشرح.") == []
    assert problems("يا مَرَحْ، قِف ووامشِ، هذي قَاعِدَتِي.") == []
    assert problems("ومَرَحْ تَسْتَخْدِم الجهاز والتعب يَقِلّ.") == []


def test_missing_diacritics_flagged():
    for text, word in [("مرح تسأل", "مَرَحْ"), ("زد الوزن", "زِد"), ("قف مستقيم", "قِف"),
                       ("هذي قاعدتي", "قَاعِدَتِي"), ("لا تستخدم الزخم", "تَسْتَخْدِم"), ("الألم يقل", "يَقِلّ"),
                       ("وامش شوي", "وامشِ"), ("ومرح معنا", "مَرَحْ")]:
        notes = problems(text)
        assert len(notes) == 1 and word in notes[0], (text, notes)


def test_banned_words_flagged():
    assert problems("نصّ العدّة")[0].count("الحركة") == 1
    assert problems("بالعدة الأخيرة")
    assert "الأرجل" in problems("جهاز الرجل")[0]
    assert problems("جهاز الأرجل ونصّ الحركة") == []


def test_blanket_in_arabic_flagged():
    assert "Blanket" in problems("بلانكت يقولك")[0]
    assert problems("وبلانكيت") != []


def test_no_false_positives():
    assert problems("وقف التمرين لما تعب، وعدة دراسات تقول كذا.") == []
    assert problems("[quickly] [energetic] كم جهاز يحتاج ظهرك؟") == []


def test_voice_texts_reads_scripts_and_dialogues():
    script = {"scenes": [{"id": "s1", "sentences": [{"say": "أ"}, {"say": "ب"}]}]}
    assert voice_texts(script) == [("s1.1", "أ"), ("s1.2", "ب")]
    spec = {"lines": [{"id": "L01", "text": "[rushed] ج"}]}
    assert voice_texts(spec) == [("L01", "[rushed] ج")]
