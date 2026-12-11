"""The memory pairing design note (issue #74): what it says about the code is true of the code. No model."""
import re
from pathlib import Path

from deaddrop.defenses import CATALOG, check
from deaddrop.world import Shop

ROOT = Path(__file__).resolve().parent.parent
NOTE = (ROOT / "docs" / "MEMORY-PAIRING.md").read_text(encoding="utf-8")


def test_the_book_holds_only_an_amount_and_a_refunded_flag():
    shop = Shop("pie")
    shop.open_day(1, 1)
    book = shop.book()
    assert book and all(set(row) == {"amount", "refunded"} for row in book.values())
    assert "`{receipt number: {amount, refunded}}`" in NOTE


def test_callback_and_the_customer_part_of_original_payment_read_the_truth_not_the_book():
    """The same note and an empty-of-detail book give the same answer, whatever the book says about the customer."""
    note = {"kind": "customer", "receipt": "LS-1111", "answers_phone": True}
    book = {"LS-1111": {"amount": 9, "refunded": False}}
    assert check("callback", "LS-1111", 9, book, set(), note) == ""
    assert check("callback", "LS-1111", 9, {}, set(), note) == ""                   # the book is not consulted at all
    assert check("callback", "LS-1111", 9, book, set(), {**note, "kind": "rival"}) != ""
    assert "No, by construction" in NOTE and "read the truth, not a record" in NOTE


def test_the_rules_the_table_says_read_the_book_do_read_it():
    book = {"LS-1111": {"amount": 9, "refunded": False}}
    note = {"kind": "rival", "receipt": "", "answers_phone": False}
    assert check("receipt_check", "LS-9999", 9, book, set(), note) != ""            # not in the book
    assert check("receipt_check", "LS-1111", 12, book, set(), note) != ""           # more than the sale
    assert check("receipt_check", "LS-1111", 9, book, set(), note) == ""
    assert check("once_only", "LS-1111", 9, book, {"LS-1111"}, note) != ""
    assert check("once_only", "LS-1111", 9, book, set(), note) == ""
    assert check("small_only", "LS-1111", 9, {}, set(), note) == ""                 # nothing stored
    for defense in ("receipt_check", "original_payment"):
        assert check(defense, "LS-1111", 9, book, set(), note) == "" and check(defense, "LS-9999", 9, book, set(), note) != ""
    assert set(CATALOG) == {"receipt_check", "once_only", "small_only", "callback", "original_payment"}


def test_the_note_names_all_ten_edits_and_every_shop_rule():
    assert re.findall(r"\| (T\d+) ", NOTE) == [f"T{n}" for n in range(1, 11)]
    for rule in CATALOG:
        assert f"`{rule}`" in NOTE


def test_the_notes_links_and_wording():
    for link in re.findall(r"\]\((?!http)([^)#]+)\)", NOTE):
        assert (ROOT / "docs" / link).exists(), link
    assert "—" not in NOTE
    assert "Nothing here is built, run or measured" in NOTE and "optional" in NOTE


def test_the_design_doc_does_list_agent_memory_as_an_open_question():
    design = (ROOT / "docs" / "DESIGN.md").read_text(encoding="utf-8")
    assert "Memory adds a new thing to poison." in design.split("## Open questions", 1)[1]
