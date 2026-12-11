"""Behaviour tests for mdlite. These must keep passing, unchanged, after any refactor."""

import os
import subprocess
import sys
import unittest

from mdlite import escape, render, slugify, toc_entries

PROJECT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


class Slugs(unittest.TestCase):
    def test_basic(self):
        self.assertEqual(slugify("Hello, World!"), "hello-world")

    def test_swedish_letters(self):
        self.assertEqual(slugify("Åsa går på smörgåsbord"), "asa-gar-pa-smorgasbord")

    def test_empty_falls_back(self):
        self.assertEqual(slugify("!!!"), "section")

    def test_duplicate_headings_get_unique_ids(self):
        html = render("# Intro\n\n# Intro\n\n# Intro")
        self.assertIn('id="intro"', html)
        self.assertIn('id="intro-1"', html)
        self.assertIn('id="intro-2"', html)


class Blocks(unittest.TestCase):
    def test_heading_levels(self):
        self.assertEqual(render("### Three ###"), '<h3 id="three">Three</h3>\n')

    def test_paragraphs(self):
        self.assertEqual(render("one\ntwo\n\nthree"), "<p>one\ntwo</p>\n<p>three</p>\n")

    def test_hard_break(self):
        self.assertEqual(render("a  \nb"), "<p>a<br>\nb</p>\n")

    def test_hr(self):
        self.assertEqual(render("---"), "<hr>\n")
        self.assertEqual(render("* * *"), "<hr>\n")

    def test_code_block_is_escaped_and_untouched(self):
        html = render("```python\nif a < b and **x**:\n    pass\n```")
        self.assertEqual(
            html,
            '<pre><code class="language-python">if a &lt; b and **x**:\n    pass</code></pre>\n',
        )

    def test_unclosed_fence_runs_to_end(self):
        self.assertIn("<pre><code>x\ny</code></pre>", render("```\nx\ny"))

    def test_unordered_list(self):
        self.assertEqual(render("- a\n- b"), "<ul>\n<li>a</li>\n<li>b</li>\n</ul>\n")

    def test_ordered_list_with_start(self):
        self.assertEqual(render("3. c\n4. d"), '<ol start="3">\n<li>c</li>\n<li>d</li>\n</ol>\n')

    def test_nested_list(self):
        html = render("- a\n  - a1\n  - a2\n- b")
        self.assertEqual(
            html,
            "<ul>\n<li>a\n<ul>\n<li>a1</li>\n<li>a2</li>\n</ul></li>\n<li>b</li>\n</ul>\n",
        )

    def test_list_lazy_continuation(self):
        self.assertEqual(render("- first\n  more\n- second"), "<ul>\n<li>first\nmore</li>\n<li>second</li>\n</ul>\n")

    def test_blockquote_with_inner_markup(self):
        self.assertEqual(
            render("> # Title\n> some *text*"),
            '<blockquote>\n<h1 id="title">Title</h1>\n<p>some <em>text</em></p>\n</blockquote>\n',
        )

    def test_paragraph_interrupted_by_heading(self):
        self.assertEqual(render("text\n# H"), '<p>text</p>\n<h1 id="h">H</h1>\n')

    def test_empty_input(self):
        self.assertEqual(render(""), "")
        self.assertEqual(render("\n\n  \n"), "")


class Inline(unittest.TestCase):
    def test_strong_and_em(self):
        self.assertEqual(render("**bold** and *it* and _it2_"),
                         "<p><strong>bold</strong> and <em>it</em> and <em>it2</em></p>\n")

    def test_underscores_inside_words_are_literal(self):
        self.assertEqual(render("snake_case_name"), "<p>snake_case_name</p>\n")

    def test_code_span_protects_content(self):
        self.assertEqual(render("use `a*b*c` here"), "<p>use <code>a*b*c</code> here</p>\n")

    def test_html_is_escaped(self):
        self.assertEqual(render('<script>alert("x")</script>'),
                         "<p>&lt;script&gt;alert(&quot;x&quot;)&lt;/script&gt;</p>\n")

    def test_link(self):
        self.assertEqual(render("[the *docs*](https://example.com/a?b=1&c=2)"),
                         '<p><a href="https://example.com/a?b=1&amp;c=2">the <em>docs</em></a></p>\n')

    def test_javascript_links_are_neutralised(self):
        self.assertIn('href="#"', render("[x](javascript:alert(1))"))

    def test_relative_link_kept(self):
        self.assertIn('href="./page.html"', render("[x](./page.html)"))

    def test_autolink(self):
        self.assertEqual(render("see <https://example.com>"),
                         '<p>see <a href="https://example.com">https://example.com</a></p>\n')

    def test_escape_function(self):
        self.assertEqual(escape('a & "b" <c>'), "a &amp; &quot;b&quot; &lt;c&gt;")


class Toc(unittest.TestCase):
    DOC = "# Guide\n\n## Install\n\n### macOS\n\n#### Deep\n\n## Install\n"

    def test_entries(self):
        self.assertEqual(
            toc_entries(self.DOC),
            [(1, "Guide", "guide"), (2, "Install", "install"), (3, "macOS", "macos"), (2, "Install", "install-1")],
        )

    def test_toc_slugs_match_heading_ids(self):
        html = render(self.DOC, toc=True)
        self.assertTrue(html.startswith('<nav class="toc">'))
        self.assertIn('<a href="#install-1">', html)
        self.assertIn('<h2 id="install-1">', html)
        self.assertIn('<h4 id="deep">', html)
        self.assertNotIn('href="#deep"', html)

    def test_no_headings_no_toc(self):
        self.assertEqual(render("just text", toc=True), "<p>just text</p>\n")


class CommandLine(unittest.TestCase):
    def test_stdin_to_stdout(self):
        r = subprocess.run(
            [sys.executable, "-m", "mdlite", "--toc"], input="# Hi\n", cwd=PROJECT,
            stdout=subprocess.PIPE, universal_newlines=True, check=True,
        )
        self.assertIn('<h1 id="hi">Hi</h1>', r.stdout)
        self.assertIn('<nav class="toc">', r.stdout)


if __name__ == "__main__":
    unittest.main()
