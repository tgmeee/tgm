"""Convert the public Book-Crossing CSV dump to this project's JSON/CSV format.

Expected raw files under --raw-dir:
  BX-Books.csv
  BX-Users.csv
  BX-Book-Ratings.csv

The full Book-Crossing dataset is available from the GroupLens Book-Crossing page.
This script keeps the project reproducible without requiring the large raw dataset
inside the GitHub repository.
"""
from __future__ import annotations
import argparse, csv, json, random
from pathlib import Path
from collections import Counter, defaultdict

CATEGORIES = ["literature", "history", "business", "computer_science", "data_science", "psychology", "science"]

def infer_category(title: str) -> str:
    t = (title or "").lower()
    if any(x in t for x in ["computer", "program", "data", "web", "java", "python"]):
        return "computer_science"
    if any(x in t for x in ["business", "management", "money", "market"]):
        return "business"
    if any(x in t for x in ["history", "war", "empire"]):
        return "history"
    if any(x in t for x in ["mind", "psychology", "brain"]):
        return "psychology"
    if any(x in t for x in ["science", "physics", "biology"]):
        return "science"
    return "literature"

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--raw-dir", required=True)
    ap.add_argument("--out-dir", default="data_bookcrossing")
    ap.add_argument("--min-rating", type=int, default=1)
    ap.add_argument("--max-users", type=int, default=5000)
    ap.add_argument("--max-books", type=int, default=10000)
    ap.add_argument("--seed", type=int, default=42)
    args = ap.parse_args()
    random.seed(args.seed)
    raw = Path(args.raw_dir); out = Path(args.out_dir); out.mkdir(parents=True, exist_ok=True)
    ratings_path = raw / "BX-Book-Ratings.csv"
    books_path = raw / "BX-Books.csv"
    users_path = raw / "BX-Users.csv"

    ratings = []
    user_count = Counter(); book_count = Counter()
    with ratings_path.open('r', encoding='latin-1', newline='') as f:
        reader = csv.DictReader(f, delimiter=';')
        for row in reader:
            rating = int(row['Book-Rating'])
            if rating < args.min_rating:
                continue
            uid, isbn = row['User-ID'], row['ISBN']
            ratings.append((uid, isbn, rating))
            user_count[uid] += 1; book_count[isbn] += 1
    keep_users = set(u for u, _ in user_count.most_common(args.max_users))
    keep_books = set(b for b, _ in book_count.most_common(args.max_books))
    ratings = [(u,b,r) for u,b,r in ratings if u in keep_users and b in keep_books]
    rating_by_book = defaultdict(list)
    for u,b,r in ratings:
        rating_by_book[b].append(r)

    books = []
    with books_path.open('r', encoding='latin-1', newline='') as f:
        reader = csv.DictReader(f, delimiter=';')
        for row in reader:
            isbn = row['ISBN']
            if isbn not in keep_books:
                continue
            rs = rating_by_book.get(isbn, [])
            cat = infer_category(row.get('Book-Title',''))
            books.append({
                'id': isbn,
                'title': row.get('Book-Title',''),
                'authors': [row.get('Book-Author','Unknown')],
                'year': int(row.get('Year-Of-Publication') or 0) if str(row.get('Year-Of-Publication','0')).isdigit() else 0,
                'publisher': row.get('Publisher',''),
                'categories': [cat],
                'tags': [cat, row.get('Book-Author','Unknown').lower().replace(' ', '_')],
                'difficulty': 'intermediate',
                'rating': round(sum(rs)/len(rs), 3) if rs else 0,
                'popularity': round(min(len(rs)/200, 1), 4),
                'review_count': len(rs),
                'summary': f"Book-Crossing item: {row.get('Book-Title','')} by {row.get('Book-Author','Unknown')}."
            })

    user_interests = defaultdict(Counter)
    for u,b,r in ratings:
        if r >= 7:
            cat = next((book['categories'][0] for book in books if book['id'] == b), 'literature')
            user_interests[u][cat] += 1
    users = []
    with users_path.open('r', encoding='latin-1', newline='') as f:
        reader = csv.DictReader(f, delimiter=';')
        for row in reader:
            uid = row['User-ID']
            if uid not in keep_users:
                continue
            interests = [c for c,_ in user_interests[uid].most_common(3)] or ['literature']
            liked = [b for u,b,r in ratings if u == uid and r >= 8][:10]
            users.append({'id': uid, 'name': f"BXUser{uid}", 'age': int(row.get('Age') or 0) if str(row.get('Age','0')).isdigit() else 0, 'location': row.get('Location',''), 'interests': interests, 'preferred_difficulty': 'intermediate', 'liked_books': liked})

    with (out/'books.json').open('w', encoding='utf-8') as f: json.dump(books, f, ensure_ascii=False, indent=2)
    with (out/'users.json').open('w', encoding='utf-8') as f: json.dump(users, f, ensure_ascii=False, indent=2)
    with (out/'reviews.csv').open('w', encoding='utf-8', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=['user_id','book_id','rating','timestamp','review_text'])
        writer.writeheader()
        for u,b,r in ratings:
            writer.writerow({'user_id':u, 'book_id':b, 'rating':r, 'timestamp':'', 'review_text':f'Book-Crossing explicit rating {r}'})
    info = {'source':'Book-Crossing public dataset', 'num_users':len(users), 'num_books':len(books), 'num_reviews':len(ratings)}
    (out/'dataset_info.json').write_text(json.dumps(info, ensure_ascii=False, indent=2), encoding='utf-8')
    print(json.dumps(info, ensure_ascii=False, indent=2))

if __name__ == '__main__':
    main()
