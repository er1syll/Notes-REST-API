from typing import Annotated

from fastapi import APIRouter, HTTPException, Query, Response, status

from app.deps import PaginationDep

from app.schemas import NoteCreate, NoteRead, NoteUpdate
router = APIRouter(prefix="/notes",tags=['notes'])

notes_db: dict[int, NoteRead] = {}
_next_id: int = 1


def _generate_id() -> int:
    global _next_id
    note_id = _next_id
    _next_id += 1
    return note_id


@router.get("", response_model=list[NoteRead])
def list_todos(
    pagination: PaginationDep,
    done: Annotated[bool | None, Query(description="Filter by completion status")] = None,
    q: Annotated[str | None, Query(min_length=1, description="Search text in title or description")] = None,
) -> list[NoteRead]:
    items = list(notes_db.values())

    if done is not None:
        items = [note for note in items if note.done == done]

    if q is not None:
        needle = q.lower()
        items = [
            note
            for note in items
            if needle in note.title.lower()
            or (note.description is not None and needle in note.description.lower())
        ]

    return items[pagination.offset : pagination.offset + pagination.limit]



@router.get("/{note_id}", response_model=NoteRead)
def get_note(note_id: int) -> NoteRead:
    note = notes_db.get(note_id)
    if note is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Note not found",
        )
    return note

@router.post("", response_model=NoteRead, status_code=status.HTTP_201_CREATED)
def create_note(payload: NoteCreate) -> NoteRead:
    note_id = _generate_id()
    note = NoteRead(id=note_id, **payload.model_dump())
    notes_db[note_id] = note
    return note


@router.patch("/{note_id}", response_model=NoteRead)
def update_note(note_id: int, payload: NoteUpdate) -> NoteRead:
    existing = notes_db.get(note_id)
    if existing is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Note not found",
        )

    update_data = payload.model_dump(exclude_unset=True)
    if ("title" in update_data and update_data["title"] is None) or (
        "done" in update_data and update_data["done"] is None
    ):
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="title and done cannot be null",
        )

    updated = existing.model_copy(update=update_data)
    notes_db[note_id] = updated
    return updated

@router.delete(
    "/{note_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    response_model=None,
)
def delete_note(note_id: int) -> Response:
    if note_id not in notes_db:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Note not found",
        )
    del notes_db[note_id]
    return Response(status_code=status.HTTP_204_NO_CONTENT)