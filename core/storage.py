def signed_url(file_field, expiration=300):
    """Return a URL for media; S3 backends sign automatically via querystring_auth."""
    if not file_field:
        return ""
    return file_field.url
