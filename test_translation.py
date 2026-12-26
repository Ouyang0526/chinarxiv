import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import Mock

from arxiv_translator import ArxivTranslator
from step3_content_splitter import LaTeXContentSplitter
from step5_result_merger import LaTeXResultMerger


class TranslationTests(unittest.TestCase):
    def test_compile_failure_keeps_tex_but_reports_failure(self):
        with TemporaryDirectory() as folder:
            app = ArxivTranslator(folder, folder, folder, api_key="test")
            app.downloader.download_and_extract = Mock(return_value=(True, folder, ""))
            source = r"""\documentclass{article}
\begin{document}
\section{Intro}
\end{document}"""
            app.parser.parse_and_merge = Mock(return_value=(True, source, ""))
            app.translator.translate_segments = Mock(return_value=(True, ["引言"], [""]))
            app.compiler.compile_translated_latex = Mock(return_value=(False, "offline", ""))

            ok, path, _ = app.translate_arxiv("2610.21634", compile_pdf=False)
            self.assertTrue(ok)
            self.assertEqual(app.merger.merge_stats["merged_segments"], 1)
            ok, error, details = app.translate_arxiv("2610.21634", compile_pdf=True)
            self.assertFalse(ok)
            self.assertFalse(app.translation_stats["final_success"])
            self.assertIn("offline", error)
            self.assertIn(error, details["errors"])
            self.assertTrue(Path(path).is_file())

    def test_short_headings(self):
        source = r"""\section{Intro}\label{intro}
\subsection*{Setup}
\subsubsection[Short]{Using \emph{anchors}}
\begin{lstlisting}\section{Example}\end{lstlisting}"""
        segments, structure = LaTeXContentSplitter().split_latex_with_full_protection(source)
        self.assertEqual(segments, ["Intro", "Setup", r"Using \emph{anchors}"])
        self.assertEqual("".join(item["content"] for item in structure), source)

    def test_warning_follows_entire_abstract(self):
        abstract = "\\begin{abstract}First line\nSecond line\\end{abstract}"
        result = LaTeXResultMerger().add_translation_warning(abstract + r"\section{Intro}")
        self.assertTrue(result.startswith(abstract))
        self.assertLess(result.index("警告"), result.index(r"\section"))
