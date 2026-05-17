import requests
from bs4 import BeautifulSoup
import pandas as pd

BASE_URL = "https://books.toscrape.com/catalogue/page-{}.html"
SITE_URL = "https://books.toscrape.com/catalogue/"


def get_page(url):

    response = requests.get(url)
    response.encoding = "utf-8"

    if response.status_code != 200:
        return None

    return BeautifulSoup(response.text, "lxml")


def parse_books_from_page(soup):

    books = []
    articles = soup.find_all("article", class_="product_pod")

    for book in articles:

        name = book.h3.a["title"]

        price = book.find("p", class_="price_color").text
        price = price.replace("£", "").strip().replace(".", ",")

        relative_url = book.h3.a["href"]
        product_url = SITE_URL + relative_url.replace("../../../", "")

        books.append({
            "nome": name,
            "preco": price,
            "url": product_url
        })

    return books

def scrape_all_books():

    all_books = []
    page = 1

    print("Iniciando raspagem...\n")

    while True:
        url = BASE_URL.format(page)
        soup = get_page(url)

        if soup is None:
            print(f"Página {page} não encontrada. Encerrando.")
            break

        books = parse_books_from_page(soup)

        if not books:
            print(f"Nenhum livro encontrado na página {page}. Encerrando.")
            break

        all_books.extend(books)
        print(f"Página {page:>2} coletada — {len(books)} livros ({len(all_books)} no total)")
        page += 1

    print(f"\nTotal coletado: {len(all_books)} livros")

    df = pd.DataFrame(all_books, columns=["nome", "preco", "url"])
    df.to_excel("itens.xlsx", index=False)

    print("✅ Dados salvos em itens.xlsx")

if __name__ == "__main__":
    scrape_all_books()