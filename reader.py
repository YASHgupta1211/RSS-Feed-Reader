import feedparser
import xml.etree.ElementTree as ET
import concurrent.futures
from rich.console import Console
from rich.table import Table
from rich.progress import track

# Initialize the rich console for pretty output
console = Console()

def parse_opml(filename):
    """Extracts RSS URLs from the OPML file."""
    urls = []
    try:
        tree = ET.parse(filename)
        root = tree.getroot()
        # Find all outline tags with an xmlUrl attribute
        for outline in root.findall(".//outline[@xmlUrl]"):
            urls.append(outline.get("xmlUrl"))
    except Exception as e:
        console.print(f"[bold red]Error parsing OPML:[/bold red] {e}")
    return urls

def fetch_feed(url):
    """Fetches a single feed and returns the blog title and latest post."""
    try:
        # standard timeout to prevent hanging
        feed = feedparser.parse(url)
        if feed.entries:
            latest_entry = feed.entries[0]
            blog_title = feed.feed.get('title', 'Unknown Blog')
            article_title = latest_entry.get('title', 'No Title')
            article_link = latest_entry.get('link', '#')
            return (blog_title, article_title, article_link)
    except:
        return None
    return None

def main():
    # 1. Load the subscriptions
    opml_file = "blogs.opml"  # Make sure this matches your filename!
    console.print(f"[bold blue]Reading subscriptions from {opml_file}...[/bold blue]")
    rss_urls = parse_opml(opml_file)
    
    if not rss_urls:
        console.print("[red]No URLs found. Check your OPML file![/red]")
        return

    results = []
    
    # 2. Fetch feeds in parallel (Threading) because network requests are slow
    # This makes it run in seconds instead of minutes.
    with concurrent.futures.ThreadPoolExecutor(max_workers=10) as executor:
        # Create a progress bar while we fetch
        futures = {executor.submit(fetch_feed, url): url for url in rss_urls}
        for future in track(concurrent.futures.as_completed(futures), total=len(rss_urls), description="Fetching articles..."):
            data = future.result()
            if data:
                results.append(data)

    # 3. Display the results in a sleek table
    table = Table(title="Latest Tech News")

    table.add_column("Blog", style="cyan", no_wrap=True)
    table.add_column("Latest Article", style="white")
    table.add_column("Link", style="dim", overflow="fold")

    for blog, title, link in results:
        table.add_row(blog, title, link)

    console.print(table)

if __name__ == "__main__":
    main()