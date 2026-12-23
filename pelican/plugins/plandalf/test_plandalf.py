import unittest

from .plandalf import render, settings


class TestPlugin(unittest.TestCase):
    def test_host(self):
        self.assertEqual(settings({}), ("admin.plandalf.dev", "live", False))
        for host in [
            "plandalf.dev",
            "-x.plandalf.dev",
            "a..plandalf.dev",
            "a.plandalf.dev:443",
            "a.plandalf.dev/",
            "a.plandalf.dev.evil",
            'x".plandalf.dev',
            None,
        ]:
            with self.assertRaises(ValueError):
                settings({"PLANDALF_HOST": host})

    def test_escape(self):
        button = render(
            """plandalf-buy https://example.org/c/item/?a=2 label='<b>&' css='x" onclick="bad' mode=test size=compact timer=sale""",
            "live",
        )
        for value in [
            'present="item"',
            'mode="test"',
            'size="compact"',
            'apply-promo="sale"',
            "&lt;b&gt;&amp;",
            "x&quot; onclick=&quot;bad",
        ]:
            self.assertIn(value, button)

    def test_bad_tags(self):
        for value in [
            "buy",
            "checkout /",
            "buy x timer=../",
            "timer <bad>",
            "timer sale frame=modal",
            "buy x align=top",
            "buy x mode=live mode=test",
            "buy x size=small",
            "buy x frame=embedded",
            "buy https://shop.example/",
            "buy x css=''",
        ]:
            with self.assertRaises(ValueError):
                render("plandalf-" + value, "live")

    def test_defaults(self):
        self.assertIn('mode="test"', render("plandalf-checkout course", "test"))
        self.assertEqual(
            render("plandalf-timer sale frame=bar", "live"),
            '<div data-plandalf-promo="sale" data-plandalf-frame="bar"></div>',
        )
