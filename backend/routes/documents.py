from pathlib import Path
import shutil
import uuid

from fastapi import (
    APIRouter,
    File,
    HTTPException,
    Query,
    UploadFile
)

from backend.services.document_processor import (
    clean_text,
    extract_text_from_pdf,
    split_text_into_chunks
)

from backend.services.vector_store import (
    search_knowledge_base,
    store_document_chunks
)


router = APIRouter(
    prefix="/documents",
    tags=["Documents"]
)


PROJECT_ROOT = Path(__file__).resolve().parents[2]

KNOWLEDGE_BASE_DIR = (
    PROJECT_ROOT / "knowledge_base"
)

KNOWLEDGE_BASE_DIR.mkdir(
    parents=True,
    exist_ok=True
)


@router.post("/upload")
async def upload_document(
    file: UploadFile = File(...)
):
    if not file.filename:
        raise HTTPException(
            status_code=400,
            detail="File name is missing"
        )

    file_extension = (
        Path(file.filename)
        .suffix
        .lower()
    )

    if file_extension != ".pdf":
        raise HTTPException(
            status_code=400,
            detail=(
                "Only PDF files are currently supported"
            )
        )

    document_id = uuid.uuid4().hex

    unique_filename = (
        f"{document_id}_{Path(file.filename).name}"
    )

    file_path = (
        KNOWLEDGE_BASE_DIR /
        unique_filename
    )

    try:
        with file_path.open("wb") as buffer:
            shutil.copyfileobj(
                file.file,
                buffer
            )

        extracted_text = (
            extract_text_from_pdf(
                file_path
            )
        )

        if not extracted_text.strip():
            file_path.unlink(
                missing_ok=True
            )

            raise HTTPException(
                status_code=400,
                detail=(
                    "No readable text found in the PDF"
                )
            )

        cleaned_text = clean_text(
            extracted_text
        )

        chunks = split_text_into_chunks(
            cleaned_text
        )

        stored_chunks = (
            store_document_chunks(
                document_id=document_id,
                filename=file.filename,
                chunks=chunks
            )
        )

        return {
            "message": (
                "Document processed and stored "
                "in the vector database successfully"
            ),
            "document_id": document_id,
            "original_filename": file.filename,
            "stored_filename": unique_filename,
            "total_characters": len(
                cleaned_text
            ),
            "total_chunks": len(chunks),
            "stored_chunks": stored_chunks,
            "sample_chunk": (
                chunks[0]
                if chunks
                else None
            )
        }

    except HTTPException:
        raise

    except Exception as error:
        file_path.unlink(
            missing_ok=True
        )

        raise HTTPException(
            status_code=500,
            detail=(
                "Document processing failed: "
                f"{str(error)}"
            )
        )

    finally:
        await file.close()


@router.get("/search")
def search_documents(
    query: str = Query(
        ...,
        min_length=2
    ),
    limit: int = Query(
        3,
        ge=1,
        le=10
    )
):
    try:
        results = search_knowledge_base(
            query=query,
            limit=limit
        )

        return {
            "query": query,
            "results_count": len(results),
            "results": results
        }

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=(
                "Knowledge base search failed: "
                f"{str(error)}"
            )
        )