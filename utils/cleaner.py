from PIL import Image
from PyPDF2 import PdfReader, PdfWriter


def remove_image_metadata(input_path, output_path):
    try:
        image = Image.open(input_path)

        # Create new image (removes EXIF)
        clean_image = Image.new(image.mode, image.size)
        clean_image.putdata(list(image.getdata()))

        clean_image.save(output_path)
        return "Metadata removed successfully"

    except Exception as e:
        return str(e)


def remove_pdf_metadata(input_path, output_path):
    try:
        reader = PdfReader(input_path)
        writer = PdfWriter()

        for page in reader.pages:
            writer.add_page(page)

        # Remove metadata
        writer.add_metadata({})

        with open(output_path, "wb") as f:
            writer.write(f)

        return "Metadata removed successfully"

    except Exception as e:
        return str(e)