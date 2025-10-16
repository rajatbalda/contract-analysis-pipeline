import os
from typing import Optional


def read_text_from_file(path: str) -> str:
	"""Read text content from a file. Supports .txt, .docx, .pdf"""
	ext = os.path.splitext(path)[1].lower()
	if ext == ".txt":
		return _read_txt(path)
	elif ext == ".docx":
		return _read_docx(path)
	elif ext == ".pdf":
		return _read_pdf(path)
	else:
		raise ValueError(f"Unsupported file type: {ext}")


def _read_txt(path: str) -> str:
	with open(path, "r", encoding="utf-8", errors="replace") as f:
		return f.read()


def _read_docx(path: str) -> str:
	try:
		from docx import Document
		doc = Document(path)
		return "\n".join(p.text for p in doc.paragraphs)
	except ImportError as e:
		raise ImportError("python-docx is required to read .docx files. Install with: pip install python-docx") from e


def _read_pdf(path: str) -> str:
	try:
		from pypdf import PdfReader
		reader = PdfReader(path)
		texts = []
		for page in reader.pages:
			texts.append(page.extract_text() or "")
		return "\n".join(texts)
	except ImportError as e:
		raise ImportError("pypdf is required to read .pdf files. Install with: pip install pypdf") from e
