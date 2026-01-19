from asyncio import run
from turtle import title
from playwright.sync_api import sync_playwright, TimeoutError


def extract_metadata(page):
    """Extract title, DOI, and Scopus URL from the paper page"""

    page.wait_for_selector("p[data-testid='doi']")

    title = page.locator("span.truncate").first.inner_text()
    doi = page.locator("p[data-testid='doi']").inner_text().strip()
    url = page.locator("section[data-testid='abstract-body-section'] a[href][target='_blank']").first.get_attribute("href")
    

    print("\n📄 Paper found")
    print("Title:", title)
    print("DOI:", doi)
    print("Scopus URL:", url)

    return title, doi, url


def try_open_fulltext(context, page, doi, url, title):
    """Try multiple strategies to open full text in a new tab"""

    # 1️⃣ Try DOI resolver
    if doi:
        doi_url = f"https://doi.org/{doi}"
        print("🔍 Trying DOI:", doi_url)
        fulltext_page = page.context.new_page()
        fulltext_page.goto(doi_url, timeout=15000)
        return fulltext_page
        

    # 2️⃣ Fallback: open Scopus page
    if url:
        print("🔍 Falling back to Scopus publisher page")
        fulltext_page = page.context.new_page()
        fulltext_page.goto(url)
        return fulltext_page

    if title:
        print("🔍 Trying title-based search")
        fulltext_page = page.context.new_page()
        fulltext_page.goto(f"https://www.google.com/search?q={title}")
        return fulltext_page

    return None


def main():
    with sync_playwright() as p:
        context = p.chromium.launch_persistent_context(
            user_data_dir=r"C:\Users\DELL\Apps\VS code\user_context",
            headless=False,
            viewport={"width": 1280, "height": 580}
        )

        page = context.pages[0] if context.pages else context.new_page()

        # 🔴 YOU must start Rayyan manually
        page.goto("https://new.rayyan.ai")



        input("👉 Log in, open a paper, then press ENTER to start automation...")

        while True:
            try:
                # 1. Extract info
                title, doi, url = extract_metadata(page)

                # 2. Try full-text search
                fulltext_page = try_open_fulltext(context, page, doi, url, title)

                if fulltext_page:
                    print("✅ Full text page opened in new tab")
                else:
                    print("❌ Could not find full text")

                # 3. Pause for manual decision
                current_url = page.url

                print("🖱️ Waiting for Include or Exclude click...")
                page.wait_for_function(
                    "url => window.location.href !== url",
                    arg=current_url
                )       

                # 4. Clean up extra tabs
                for tab in context.pages:
                    if tab != page:
                        tab.close()


                
            except TimeoutError:
                print("⚠️ Could not find expected elements. Are you on a paper page?")
                input("Fix the page manually, then press ENTER to retry...")

            except KeyboardInterrupt:
                print("\n👋 Exiting.")
                break

        context.close()


run(main())

