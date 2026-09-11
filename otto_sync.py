import re
import time
import logging
from pathlib import Path
from playwright.sync_api import sync_playwright


class OttoSync:
    def __init__(self, trans_dict, base_url):
        """Initializes the class with a pre-loaded transaction dictionary."""
        self.trans_dict = trans_dict
        self.base_url = base_url
        self.playwright = None
        self.browser = None
        self.page = None

    def __enter__(self):
        """Starts Playwright and connects to the existing Chrome instance."""
        self.playwright = sync_playwright().start()
        try:
            # self.browser = self.playwright.chromium.connect_over_cdp(
            #     "http://localhost:9222", slow_mo=1000
            # )

            self.browser = self.playwright.chromium.connect_over_cdp(
                "http://127.0.0.1:9222", slow_mo=1000
            )

            context = self.browser.contexts[0]
            self.page = context.pages[0]
            logging.info("Connected to Chrome CDP (Port 9222).")
        except Exception as e:
            logging.error(
                "Could not connect to Chrome. Is it open with --remote-debugging-port=9222?"
            )
            raise e  # Pass the error up so main.py catches it

        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        """Ensures Playwright closes safely when the 'with' block ends."""
        if self.playwright:
            self.playwright.stop()
            logging.info("Playwright session closed.")

    def process_file(self, file_path):
        """
        Processes a single file passed from main.py.
        Returns True if successful, False if it fails.
        """
        if not self.trans_dict:
            logging.error("No transactions found in CSV to process.")
            return False

        file_name = Path(file_path).name.lower()

        # Extract the match token: the text after the last space in the
        # filename (extension stripped), lowercased. Falls back to the
        # whole stem when there is no space in the filename.
        stem = Path(file_path).stem.lower()
        if " " in stem:
            match_token = stem.rsplit(" ", 1)[-1]
        else:
            match_token = stem

        # 1. Match the file to a transaction in the CSV
        transaction_id = None
        invoice_num = None
        match_type = None

        # Pass 1 — exact match: the extracted token must equal the invoice
        # number exactly. No substring/partial matching is performed here —
        # substring matching was the source of false positives (e.g. list
        # entry '1348' incorrectly matching token 'inv134863').
        for trans, inv in self.trans_dict.items():
            if inv.lower() == match_token:
                transaction_id = trans
                invoice_num = inv
                match_type = "exact"
                break

        # Pass 2 — reserved for a future, safe partial-match rule.
        # Intentionally left inactive: no safe partial rule has been
        # defined yet (substring matching produced false positives such as
        # '123456' matching token '123456-001'). partial_count/logging in
        # main.py remain in place for when a rule is added here.

        if not transaction_id:
            logging.warning(f"No matching invoice found in CSV for file: {file_name}")
            return False

        if match_type == "partial":
            logging.warning(f"Partial match used for {file_name}: invoice '{invoice_num}'")

        print(f"\n🔎 [{match_type.upper()} MATCH] Transaction: {transaction_id} (Invoice: {invoice_num})")

        # 2. Run the Playwright automation for this specific file
        try:
            logging.info(
                f"Processing Transaction: {transaction_id} (Invoice: {invoice_num})"
            )

            invoice_url = f"{self.base_url}/fmax/screen/PO_INVOICE_VIEW?tranxNo={transaction_id}"
            self.page.goto(invoice_url)

            # --- NAVIGATION STEPS ---
            # self.page.get_by_role("link", name="Related Documents").click()
            self.page.get_by_role("link", name="Related Documents").evaluate("node => node.click()")
            self.page.get_by_role("button", name="Edit").evaluate("node => node.click()")
            self.page.get_by_role("button", name="Add").evaluate("node => node.click()")

            # --- UPLOAD STEPS ---
            input_selector = 'input[type="file"]'
            self.page.set_input_files(input_selector, file_path)

            # --- FORM STEPS ---
            self.page.get_by_role("button", name="Next").evaluate("node => node.click()")

            # Do these need to be self.type_input?
            type_input = self.page.get_by_role("textbox", name="Type")
            type_input.wait_for(state="visible", timeout=10000)
            doc_type = "EMAIL ATTACHMENT" if Path(file_path).suffix.lower() == ".msg" else "VENDOR INVOICE"
            type_input.fill(doc_type)

            self.page.get_by_role("button", name="Next").evaluate("node => node.click()")
            self.page.get_by_role("button", name="Save").evaluate("node => node.click()")

            # Wait for the Download link to be visible on the page
            self.page.get_by_role("link", name="Download").wait_for(
                state="visible", timeout=10000
            )

            print(
                f"\n✅ Attached {file_name} to transaction {transaction_id}"
            )

            logging.info(
                f"\n✅ Attached {file_name} to transaction {transaction_id}"
            )
            time.sleep(1)  # Short breath between transactions
            return match_type

        except Exception as e:
            logging.error(f"⚠️ Automation failed for {file_name}: {str(e)}")
            return False
