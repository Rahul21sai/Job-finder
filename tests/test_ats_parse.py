from jobfinder import guards, pdfmeta
from tests.pdfbuild import write_pdf      # EXISTING: write_pdf(path, text, pages=1)

LITERALS = ["Vudumula", "IBM", "Java", "Python", "Certified", "Workflow"]

GOOD = ("Naga Sai Rahul Vudumula\nIBM Java Python\nCertified Workflow\n"
        "nagasairahulvudumula@gmail.com\n+91 8919490495\n" + "x " * 200)

LIGATURE_FI = "ﬁ"     # the glyph pdflatex emits for "fi"  (U+FB01)
LIGATURE_FL = "ﬂ"     # ... and for "fl"                    (U+FB02)

# Those two characters cannot be *written* through pdfbuild.write_pdf: it
# encodes its content stream latin-1 with errors="replace", so U+FB01 lands in
# the PDF as "?" and extraction returns "Certi?ed" — which fails the literal
# check but never reaches the ligature check. (guards.check_ats_text_fidelity's
# own docstring says as much: "a minimal Type1 PDF cannot" embed U+FB01.)
#
# Adobe StandardEncoding, which pypdf applies to a non-embedded Helvetica that
# carries no /Encoding, maps byte 0xAE to U+FB01 and 0xAF to U+FB02. So these
# two source characters are exactly what EXTRACTS as the glyphs above, which is
# how a real pdflatex PDF carries them. Measured, not assumed — the test below
# asserts the round-trip before asserting the guard's verdict.
_FI_SOURCE = "\xae"
_FL_SOURCE = "\xaf"


def test_clean_pdf_passes(tmp_path):
    p = write_pdf(tmp_path / "ok.pdf", GOOD)
    r = guards.check_ats_parse(p, LITERALS)
    assert r.passed, r.problems
    assert r.blocking is False        # reporting guard, like length / ats_text


def test_missing_literal_fails(tmp_path):
    # Review Focus #5 - RESUME_Rahul_Metadata_Enhanced.pdf fails exactly this
    # way: AEM, Bengaluru, B.Tech and LangChain are absent from its text layer
    # while its metadata looks fine. The ligature check alone passes it, which
    # is why the literal round-trip is the PRIMARY check.
    p = write_pdf(tmp_path / "bad.pdf",
                  "Naga Sai Rahul Vudumula\nIBM Java Python\n"
                  "nagasairahulvudumula@gmail.com\n+91 8919490495\n" + "x " * 200)
    r = guards.check_ats_parse(p, LITERALS)
    assert not r.passed
    assert any("Certified" in x for x in r.problems)


def test_ligature_glyphs_fail(tmp_path):
    p = write_pdf(tmp_path / "lig.pdf",
                  "Certi" + _FI_SOURCE + "ed work" + _FL_SOURCE + "ows "
                  "Vudumula IBM Java Python Workflow\n"
                  "nagasairahulvudumula@gmail.com\n+91 8919490495\n" + "x " * 200)
    # Prove the fixture before trusting it: if pypdf ever stops applying
    # StandardEncoding here, this assertion fails loudly instead of the guard
    # silently being handed clean text.
    assert LIGATURE_FI in pdfmeta.pdf_text(p)
    assert LIGATURE_FL in pdfmeta.pdf_text(p)

    r = guards.check_ats_parse(p, LITERALS)
    assert not r.passed
    assert any("ligature" in x.lower() for x in r.problems)


def test_missing_contact_in_text_layer_fails(tmp_path):
    p = write_pdf(tmp_path / "nc.pdf",
                  "Vudumula IBM Java Python Certified Workflow\n" + "x " * 200)
    r = guards.check_ats_parse(p, LITERALS)
    assert not r.passed
    assert any("email" in x.lower() or "phone" in x.lower() for x in r.problems)


def test_thin_text_layer_fails(tmp_path):
    p = write_pdf(tmp_path / "thin.pdf", "Vudumula")
    assert not guards.check_ats_parse(p, LITERALS).passed


def test_orphan_metadata_keywords_note_but_do_not_fail(tmp_path):
    # Needs a metadata= keyword on write_pdf. Adding it is in scope for this
    # task; do NOT change the existing positional signature or its defaults,
    # because the current tests all call write_pdf(path, text).
    p = write_pdf(tmp_path / "kw.pdf", GOOD,
                  metadata={"/Keywords": "Java, Kubernetes, Microservices"})
    r = guards.check_ats_parse(p, LITERALS)
    assert r.passed                                  # non-blocking finding
    assert any("Kubernetes" in n for n in r.notes)


# ── the canary list must match the masters it is a canary for ────────────────
# ATS_LITERALS exists to prove a compiled PDF's text layer survived extraction.
# That only works if every literal is actually in the resume: a literal that is
# plausible but absent reports a false "did not survive extraction". When the
# default master moved to the single-column format it stopped containing
# Bengaluru / B.Tech / LangChain / Workflow, and every tailor run against it
# then WARNed on those four. This pins the invariant so the list cannot drift
# from the masters again without a red test.
def test_every_ats_literal_is_present_in_every_master():
    import re
    from pathlib import Path
    from jobfinder import config, latex

    masters = sorted(Path(config.MASTER_DIR).glob("*.tex"))
    assert masters, "no master .tex files found"
    texts = {m.name: latex.tex_to_text(m.read_text(encoding="utf-8"))
             for m in masters}

    missing = {}
    for literal in guards.ATS_LITERALS:
        absent = [name for name, text in texts.items() if literal not in text]
        if absent:
            missing[literal] = absent
    assert not missing, (
        "ATS_LITERALS canaries absent from some masters (they will produce "
        f"false extraction WARNs): {missing}")
