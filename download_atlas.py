#!/usr/bin/env python3
"""Script to search for and download Atlas Shrugged"""

import os
import sys

# Remove proxy environment variables
for var in ['http_proxy', 'https_proxy', 'HTTP_PROXY', 'HTTPS_PROXY',
            'GLOBAL_AGENT_HTTP_PROXY', 'GLOBAL_AGENT_HTTPS_PROXY']:
    if var in os.environ:
        del os.environ[var]

sys.path.insert(0, '/home/user/endless-library')

from src.anna_list import AnnaList
from src.io_utils import IOUtils

def main():
    searcher = AnnaList()

    print("Searching for Atlas Shrugged by Ayn Rand...")
    books = searcher.scrape("Atlas Shrugged Ayn Rand")

    if not books:
        print("No books found!")
        return None

    print(f"\nFound {len(books)} results:\n")
    for i, book in enumerate(books):
        print(f"[{i+1}] {book.title} by {book.author} ({book.size})")

    # Find the best match (Atlas Shrugged by Ayn Rand)
    best_book = None
    for book in books:
        if "atlas shrugged" in book.title.lower() and "rand" in book.author.lower():
            best_book = book
            break

    if not best_book:
        best_book = books[0]  # fallback to first result

    print(f"\nSelected: {best_book.title} by {best_book.author}")
    print(f"File size: {best_book.size}")
    print(f"MD5: {best_book.md5}")

    # Download the book
    io = IOUtils()
    success = io.download_book(best_book)

    if success:
        print(f"\nDownload successful!")
        print(f"File saved to: {best_book.filepath}")
        return best_book.filepath
    else:
        print("Download failed!")
        return None

if __name__ == "__main__":
    main()
