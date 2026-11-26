# Replaying the storefront test

The archive contains the saved baseline and all 29 saved revisions in the site folder. It also includes the model's captured candidate source, prompts, Playwright observations and screenshots for attempted revisions in the evidence folder. The lab stored the last harness version. Tool access and the Scout Troop note were added during the live run, and the retained per-attempt prompts and proof reflect those changes. The harness copy uses environment settings in place of host-specific paths and credential sources. Log references to private host paths are redacted.

## Open the frozen design review

Run the preview server from the archived directory, then open http://127.0.0.1:8791/. The gallery shows the run's stopped state and its 29 saved designs.

    python3 harness/preview.py 127.0.0.1 8791

## Verify without external services

    python3 harness/verify_archive.py

This checks the saved HTML digests, original product image, gallery thumbnails, recorded browser proof and the design-29 media mismatch. On Linux, add the browser option to rerun Playwright for every saved page and the baseline. Set CARTKEY_PLAYWRIGHT to the installed playwright-core directory, CARTKEY_CHROMIUM_DIR to Playwright's Chromium headless-shell directory and CARTKEY_NODE to a Node 20+ binary if needed. The browser test uses Bubblewrap and sudo -n to create a network-isolated namespace.

    python3 harness/verify_archive.py --browser

The frozen browser checks cover both saved sizes and the local add-to-bag demo. The visual and editorial assessment is in the report.

## Run the model driver in a separate working copy

Work from a copy of this directory, with Python and Pillow installed. The driver uses site/designs.json for its saved checkpoint. To resume a copy, put the retained evidence/designs/ tree in harness/designs/ first. The model client reads MODELBEST_API_KEY from its environment. The optional local media integration reads STILLROOM_BASE_URL. For optional Pexels photo search it reads the credential file named by PEXELS_API_KEY_FILE. Provide credentials through your own local environment.

    python3 harness/campaign.py

Read the runner's browser dependencies above before starting it. The exported folder is a frozen evaluation record.
