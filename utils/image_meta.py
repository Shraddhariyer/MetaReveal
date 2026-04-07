from PIL import Image
from PIL.ExifTags import TAGS, GPSTAGS


def convert_to_degrees(value):
    """
    Convert GPS coordinates stored in EXIF to degrees
    """
    d = value[0][0] / value[0][1]
    m = value[1][0] / value[1][1]
    s = value[2][0] / value[2][1]

    return d + (m / 60.0) + (s / 3600.0)


def extract_image_metadata(filepath):
    try:
        image = Image.open(filepath)
        exif_data = image._getexif()

        # ❌ No metadata
        if not exif_data:
            return {"info": "No EXIF metadata found"}

        metadata = {}
        gps_data = {}

        # 🔍 Extract EXIF
        for tag, value in exif_data.items():
            tag_name = TAGS.get(tag, tag)

            if tag_name == "GPSInfo":
                for key in value:
                    gps_name = GPSTAGS.get(key, key)
                    gps_data[gps_name] = value[key]
            else:
                metadata[tag_name] = str(value)

        # 📍 Process GPS data
        if gps_data:
            try:
                lat = convert_to_degrees(gps_data["GPSLatitude"])
                lon = convert_to_degrees(gps_data["GPSLongitude"])

                if gps_data.get("GPSLatitudeRef") != "N":
                    lat = -lat
                if gps_data.get("GPSLongitudeRef") != "E":
                    lon = -lon

                metadata["Latitude"] = round(lat, 6)
                metadata["Longitude"] = round(lon, 6)
                metadata["Google Maps"] = f"https://www.google.com/maps?q={lat},{lon}"

            except Exception:
                metadata["GPSInfo"] = "GPS data present but not readable"

        return metadata

    except Exception as e:
        return {"error": str(e)}