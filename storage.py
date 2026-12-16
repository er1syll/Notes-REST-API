from schemas import BookmarkRead


bookmarks_db: dict[int, BookmarkRead] = {}
_next_id: int = 1

def generate_id()->int:
    global _next_id
    bookmark_id = _next_id
    _next_id += 1
    return bookmark_id

