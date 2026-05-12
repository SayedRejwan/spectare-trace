import exifread

def extract_exif(file_path):
    with open(file_path, 'rb') as f:
        tags = exifread.process_file(f)
    return {k: str(v) for k, v in tags.items()}