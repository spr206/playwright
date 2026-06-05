1.  Invoice-Retriever
    -set ignore rules
    -'uwconnect\*'
    - Copy attachments to ./pdf-staging/mmddyy
      - Automation Options
        - Pull via Exchangelib
        - Using the exising Automate workflow that copies fssacct attachement to OneDrive
          - Pull via a Playwright workflow on Windows Explorer
          - Pull via Automate (subscription?) directly from OneDrive
    - File handling
      - Send to File-Renamer
        - pdf
      - Send directly to New\
        - xls\*?
      - Ignore
        - All other file types
          - no_extension,eml,htm\*,mhtml,mp3,wav,p7m,pages,jpg,jpeg,gif,png,rtf,tiff,txt,xml,zip
2.  File-Renamer
    - Pdf-proc
      - V.1
        - Still requires manual error checking of invoice numbers prior to moving files into ./New
          - Zip
          - Spin up Render
          - Upload
          - Click unzip
          - Click start
          - Wait
          - Click download
          - Unzip
      - V.2
        - Magic
          - fastapi
          - sqlite?
          - redis
        - no zipping
        - accomodate statements
        - ui for editing normalized Co names
        - log to ui
3.  AiM-Data-Retriever COMPLETED
    - aim_data.py
4.  Invoice-Attacher
    - otto_sync.py
      - Todo
        - Implement a --debug flag to print the call log to console.
        - Have error specific logs print to the cli after end of batch summary.
        - Rerun failed attachments once COMPLETED
          - <s>Move failed pdfs from done/mmddyy/error to the input folder and restart from the top</s>
          - Keep failed pdfs in the input folder after consecutive passes
        - Accomodate
          - Invoice format edge cases
            - '728095/1' COMPLETED
              - <s>WARNING - No matching invoice found in CSV for file: safetyspc 265406ps 728095.pdf
              - ERROR - FAILED: SafetySPC 265406ps 728095.pdf</s>
              - Log PARTIAL MATCH and EXACT MATCH with final tally at the end of the run
            - WO Closed error that pops up after clicking SAVE
              - Error Code: 7210 Cannot reopen PO 266034, WO 1131795 Phase 001 is **closed**
          - .msg files to be attached as EMAIL ATTACHMENT
        - Error Handling COMPLETED
          - The print statement in otto_sync.py uses uninitialized variables transaction_id and invoice_num inside the loop before they are assigned.
          - Add a try/except block around directory creation logic to catch permissions errors or disconnections.
        - Reliability COMPLETED
          - The current matching logic (inv.lower() in file_name) might cause false positives if one invoice number is a substring of another.

```
logs/
main.py
aim_data.py
  browse.csv
otto_sync.py
```

Playwright recorder

```
playwright codegen --user-data-dir="C:\ChromeDebugProfile" http://targeturl.com/url
```




Call log example

```
2026-04-22 07:28:36,764 - ERROR - \u26a0\ufe0f Automation failed for jci 250459ps 53738393.pdf: Locator.evaluate: Timeout 30000ms exceeded.
Call log:
  - waiting for get_by_role("button", name="Save")
    - waiting for navigation to finish...
    - navigated to "https://washington.assetworks.hosting/fmax/screen/PO_INVOICE_RELATED_DOCS_EDIT"
2026-04-22 07:28:36,764 - ERROR - FAILED: JCI 250459ps 53738393.pdf � left in source for retry
```

🔎 [EXACT MATCH] Transaction: 313911 (Invoice: 36034)

✅ Attached gravitc 268143ps 36034.pdf to transaction 313911

🔎 [EXACT MATCH] Transaction: 313723 (Invoice: 67)

✅ Attached gravitec 267696ps 36008.pdf to transaction 313723

🔎 [EXACT MATCH] Transaction: 313912 (Invoice: 575333)

✅ Attached hdi 269237hss 575333.pdf to transaction 313912