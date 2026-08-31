from fastapi import APIRouter, Request, UploadFile, File, Depends, Form
from fastapi.responses import RedirectResponse
from config import templates
from supabase_client import supabase
import pymupdf
from gemini import client as gemini_client
from dependencies import get_user

router = APIRouter(prefix="/documents", tags=["documents"])


# Chunk text
def chunk_text(text, chunk_size=500, overlap=100):
    chunks = []

    for i in range(0, len(text), chunk_size - overlap):
        chunks.append(text[i:i + chunk_size])

    return chunks


# Get a list of all the PDF names
def get_documents():
    result = supabase.table("documents").select("id", "filename").execute()

    return result.data


@router.get("/")
def documents(
    request: Request,
    user=Depends(get_user)
):
    documents = get_documents()

    return templates.TemplateResponse(
        request,
        "documents.html",
        {
            "documents": documents
        }
    )


@router.post("/create_document")
async def upload_file(
    file: UploadFile = File(...),
    user=Depends(get_user)
):
    contents = await file.read()

    supabase.storage.from_("resumes").upload(
        file.filename,
        contents,
        {
            "content-type": "application/pdf"
        }
    )

    document = supabase.table("documents").insert({
        "filename": file.filename,
        "storage_path": file.filename
    }).execute()

    document_id = document.data[0]["id"]

    pdf = pymupdf.open(
        stream=contents,
        filetype="pdf"
    )

    text = ""

    for page in pdf:
        text += page.get_text()

    chunks = chunk_text(text)

    for chunk in chunks:
        result = gemini_client.models.embed_content(
            model="gemini-embedding-001",
            contents=chunk
        )

        embedding = result.embeddings[0].values

        supabase.table("document_chunks").insert({
            "document_id": document_id,
            "content": chunk,
            "embedding": embedding
        }).execute()

    return RedirectResponse(
        url="/documents",
        status_code=303
    )


@router.post("/search")
def search(
    request: Request,
    question: str = Form(...),
    document_id: int = Form(...),
    user=Depends(get_user)
):
    result = gemini_client.models.embed_content(
        model="gemini-embedding-001",
        contents=question
    )

    query_embedding = result.embeddings[0].values

    search = supabase.rpc(
        "match_document_chunks",
        {
            "query_embedding": query_embedding,
            "match_document_id": document_id,
            "match_count": 5
        }
    ).execute()

    if search.data:
        # answer = search.data[0]["content"]
        print("QUESTION: ", question)
        for result in search.data:
            print("\n--- RETRIEVED CHUNK ---")
            print(result)

        context = "\n\n---\n\n".join(
            result["content"] for result in search.data
        )

        prompt = f"""
Answer the user's question using only the context provided below.

If the answer cannot be found in the context, say:
"I couldn't find that information in the document."

Context:{context}

User question:
{question}

Answer:
"""

        response = gemini_client.models.generate_content(
            model = "gemini-3.6-flash",
            contents=prompt
        )

        answer = response.text
    else:
        answer = "No relevant content on this"

    documents = get_documents()

    return templates.TemplateResponse(
        request,
        "documents.html",
        {
            "documents": documents,
            "answer": answer
        }
    )