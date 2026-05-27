from io import BytesIO
from unstructured.partition.auto import partition
import mimetypes


def load_document(file_bytes, filename):
    mime_type, _ = mimetypes.guess_type(filename)

    elements = partition(
        file=BytesIO(file_bytes),
        content_type=mime_type
    )
    data = "\n".join([e.text for e in elements if hasattr(e, "text")])
    return data
