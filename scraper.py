
import requests
import csv
import json
import time

from bs4 import BeautifulSoup
from urllib.parse import urljoin

BASE_URL = "https://books.toscrape.com/"

HEADERS = {
    "User-Agent": "Mozilla/5.0"
}

RATING_MAP = {
    "One": 1,
    "Two": 2,
    "Three": 3,
    "Four": 4,
    "Five": 5
}


def get_soup(url):
    response = requests.get(
        url,
        headers=HEADERS,
        timeout=20
    )

    response.raise_for_status()

    return BeautifulSoup(
        response.text,
        "html.parser"
    )


def scrape_book_page(page_url):

    soup = get_soup(page_url)

    books = []

    for item in soup.select("article.product_pod"):

        title_tag = item.select_one("h3 a")
        price_tag = item.select_one(".price_color")
        availability_tag = item.select_one(".availability")
        rating_tag = item.select_one("p.star-rating")

        if not title_tag:
            continue

        relative_url = title_tag.get("href", "")

        book_url = urljoin(
            page_url,
            relative_url
        )

        rating_word = ""

        if rating_tag:
            classes = rating_tag.get("class", [])

            rating_word = next(
                (value for value in classes
                 if value in RATING_MAP),
                ""
            )

        book = {
            "title": title_tag.get("title", ""),
            "price": price_tag.get_text(strip=True)
                     if price_tag else "",
            "availability": " ".join(
                availability_tag.stripped_strings
            ) if availability_tag else "",
            "rating": RATING_MAP.get(rating_word, ""),
            "product_url": book_url
        }

        books.append(book)

    next_link = soup.select_one("li.next a")

    next_url = (
        urljoin(page_url, next_link.get("href"))
        if next_link else None
    )

    return books, next_url


def scrape_books(max_pages=3):

    all_books = []

    current_url = BASE_URL

    page_number = 0

    while current_url and page_number < max_pages:

        page_number += 1

        print("Scraping page:", page_number)

        try:
            books, next_url = scrape_book_page(
                current_url
            )

        except requests.RequestException as error:
            print("Error:", error)
            break

        all_books.extend(books)

        current_url = next_url

        if current_url:
            time.sleep(1)

    return all_books


def save_csv(books):

    with open(
        "books_dataset.csv",
        "w",
        newline="",
        encoding="utf-8"
    ) as file:

        fieldnames = [
            "title",
            "price",
            "availability",
            "rating",
            "product_url"
        ]

        writer = csv.DictWriter(
            file,
            fieldnames=fieldnames
        )

        writer.writeheader()

        writer.writerows(books)


def save_json(books):

    with open(
        "books_dataset.json",
        "w",
        encoding="utf-8"
    ) as file:

        json.dump(
            books,
            file,
            indent=4,
            ensure_ascii=False
        )


def main():

    try:
        pages = int(
            input("Enter number of pages (1-50): ")
        )

        if not 1 <= pages <= 50:
            raise ValueError

    except ValueError:
        print("Enter a number between 1 and 50.")
        return

    books = scrape_books(pages)

    if not books:
        print("No data collected.")
        return

    save_csv(books)

    save_json(books)

    print("\nScraping completed!")

    print("Total books:", len(books))

    print("CSV file created.")

    print("JSON file created.")

    print("\nFirst five books:")

    for book in books[:5]:

        print(
            book["title"],
            book["price"],
            book["rating"]
        )


if __name__ == "__main__":
    main()
