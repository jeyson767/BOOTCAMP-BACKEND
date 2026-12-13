import cloudinary
import cloudinary.exceptions
import cloudinary.uploader
from flask import current_app


class CloudinaryConfigurationError(RuntimeError):
    pass


class CloudinaryUploadError(RuntimeError):
    pass


class CloudinaryService:
    def _configure(self):
        cloud_name = current_app.config.get("CLOUDINARY_CLOUD_NAME")
        api_key = current_app.config.get("CLOUDINARY_API_KEY")
        api_secret = current_app.config.get("CLOUDINARY_API_SECRET")
        if not all((cloud_name, api_key, api_secret)):
            raise CloudinaryConfigurationError(
                "Faltan las credenciales de Cloudinary."
            )

        cloudinary.config(
            cloud_name=cloud_name,
            api_key=api_key,
            api_secret=api_secret,
            secure=True,
        )

    def upload_image(self, image):
        self._configure()
        try:
            result = cloudinary.uploader.upload(
                image, folder="modulo-02/books", resource_type="image"
            )
        except cloudinary.exceptions.Error as exc:
            raise CloudinaryUploadError("Cloudinary rechazó la imagen.") from exc

        secure_url = result.get("secure_url")
        public_id = result.get("public_id")
        if not secure_url or not public_id:
            raise CloudinaryUploadError(
                "Cloudinary no devolvió los datos de la imagen."
            )
        return secure_url, public_id

    def delete_image(self, public_id):
        self._configure()
        try:
            cloudinary.uploader.destroy(public_id, resource_type="image")
        except cloudinary.exceptions.Error as exc:
            raise CloudinaryUploadError("No se pudo eliminar la imagen.") from exc
