import re

import pytest

from jobfinder import guards, latex, pdfmeta


class TestSafeFilename:
    def test_real_company_names_that_break_naive_sanitisation(self):
        # replace(" ","_").replace("/","-") leaves the periods and the
        # ampersand, which Windows and most ATS dislike.
        got = pdfmeta.safe_filename("Naga Sai Rahul Vudumula",
                                    "J.P. Morgan Chase & Co.", "SDE")
        assert got == "Naga_Sai_Rahul_Vudumula_J_P_Morgan_Chase_Co_SDE"
        assert not re.search(r'[<>:"/\\|?*&]', got)

    @pytest.mark.parametrize("company", [
        "American Express", "Goldman Sachs", "myKaarma", "AT&T",
        "Ernst & Young", "Yahoo!", "Booking.com", "L'Oréal",
    ])
    def test_no_reserved_characters_survive(self, company):
        got = pdfmeta.safe_filename("Rahul", company, "Engineer")
        assert not re.search(r'[<>:"/\\|?*&,\'.]', got)
        assert not got.endswith((".", " "))

    def test_role_with_slash(self):
        assert "/" not in pdfmeta.safe_filename("Rahul", "Target", "SWE AI/ML")

    def test_collapses_repeated_separators(self):
        assert "__" not in pdfmeta.safe_filename("A  B", "C -- D", "E")

    def test_windows_device_name_is_defused(self):
        assert pdfmeta.safe_filename("CON", "X", "Y").startswith("file_")

    def test_never_returns_empty(self):
        assert pdfmeta.safe_filename("", "", "") == "resume"


class TestBuildTitle:
    def test_with_company(self):
        assert pdfmeta.build_title("Rahul", "Amazon") == "Rahul - Resume (Amazon)"

    def test_without_company(self):
        assert pdfmeta.build_title("Rahul") == "Rahul - Resume"


class TestInjectHypersetup:
    KW = ["Java", "REST APIs", "R&D", "C++", "CI/CD", "100% test coverage"]

    def inject(self, tex):
        return pdfmeta.inject_hypersetup(
            tex, title="Rahul - Resume (Amazon)", author="Rahul",
            subject="SDE | Java | Python | AWS", keywords=self.KW)

    def test_overwrites_the_hardcoded_master_values(self, master_tex):
        assert "pdftitle={Naga Sai Rahul Vudumula - Resume}" in master_tex
        out = self.inject(master_tex)
        assert "pdftitle={Rahul - Resume (Amazon)}" in out
        assert "pdftitle={Naga Sai Rahul Vudumula - Resume}" not in out

    def test_adds_subject_and_keywords(self, master_tex):
        out = self.inject(master_tex)
        assert "pdfsubject={SDE | Java | Python | AWS}" in out
        assert "pdfkeywords={" in out

    def test_keywords_are_latex_escaped(self, master_tex):
        """R&D and 100% would fail the compile unescaped."""
        out = self.inject(master_tex)
        block = out[out.find(r"\hypersetup"): out.find(r"\pagestyle")]
        assert r"R\&D" in block
        assert r"100\%" in block
        # These need no escaping and must not be mangled.
        assert "C++" in block and "CI/CD" in block

    def test_preserves_unrelated_options(self, master_tex):
        out = self.inject(master_tex)
        assert "colorlinks=true" in out
        assert "urlcolor=accent" in out
        assert "linkcolor=accent" in out

    def test_is_idempotent(self, master_tex):
        once = self.inject(master_tex)
        assert self.inject(once) == once

    def test_result_is_still_balanced_latex(self, master_tex):
        out = self.inject(master_tex)
        assert latex.unbalanced_environments(out) == []
        assert out.count(r"\hypersetup") == 1

    def test_structure_guard_accepts_the_rewrite(self, master_tex):
        """The whole point: injection must not look like preamble tampering."""
        out = self.inject(master_tex)
        result = guards.check_latex_structure(master_tex, out)
        assert result.passed, result.problems

    def test_creates_a_block_when_none_exists(self):
        tex = ("\\documentclass{article}\n\\usepackage{hyperref}\n"
               "\\begin{document}\nhi\n\\end{document}\n")
        out = self.inject(tex)
        assert out.count(r"\hypersetup") == 1
        assert out.index(r"\hypersetup") < out.index(r"\begin{document}")
        assert out.index(r"\usepackage{hyperref}") < out.index(r"\hypersetup")

    def test_empty_keywords_omits_the_field(self, master_tex):
        out = pdfmeta.inject_hypersetup(master_tex, "T", "A", "S", [])
        assert "pdfkeywords=" not in out
